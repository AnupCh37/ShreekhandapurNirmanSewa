import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).parent
else:
    APP_DIR = Path(__file__).parent

DB_PATH = APP_DIR / "construction_ledger_pro.db"
ATTACH_DIR = APP_DIR / "attachments"
ATTACH_DIR.mkdir(exist_ok=True)


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def log_audit(conn, action: str, table_name: str, record_id: int, details: str):
    conn.execute(
        "INSERT INTO audit_logs (timestamp, action, table_name, record_id, details) VALUES (?, ?, ?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), action, table_name, record_id, details),
    )


# ======================================================================
# ATTACHMENT HELPERS (bill images / bank statement images)
# ======================================================================
def save_attachment(conn, owner_type: str, owner_id: int, src_path: str) -> str:
    """owner_type: 'BILL' (purchase bill image) or 'TXN' (bank payment/receipt image)."""
    src = Path(src_path)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    stored = f"{owner_type}_{owner_id}_{stamp}{src.suffix.lower()}"
    shutil.copy2(src, ATTACH_DIR / stored)
    conn.execute(
        "INSERT INTO attachments (owner_type, owner_id, file_name, original_name, added_at) VALUES (?, ?, ?, ?, ?)",
        (owner_type, owner_id, stored, src.name, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    return stored


def get_attachments(conn, owner_type: str, owner_id: int):
    return conn.execute(
        "SELECT * FROM attachments WHERE owner_type = ? AND owner_id = ? ORDER BY id",
        (owner_type, owner_id),
    ).fetchall()


def count_attachments(conn, owner_type: str, owner_id: int) -> int:
    return conn.execute(
        "SELECT COUNT(*) FROM attachments WHERE owner_type = ? AND owner_id = ?",
        (owner_type, owner_id),
    ).fetchone()[0]


def _migrate_employees(conn):
    """Older databases: add role / salary / opening balance columns to site_supervisors."""
    cols = {r["name"] for r in conn.execute("PRAGMA table_info(site_supervisors)").fetchall()}
    if "role" not in cols:
        conn.execute("ALTER TABLE site_supervisors ADD COLUMN role TEXT NOT NULL DEFAULT 'Site Supervisor'")
    if "monthly_salary" not in cols:
        conn.execute("ALTER TABLE site_supervisors ADD COLUMN monthly_salary REAL NOT NULL DEFAULT 0")
    if "opening_balance" not in cols:
        conn.execute("ALTER TABLE site_supervisors ADD COLUMN opening_balance REAL NOT NULL DEFAULT 0")


def _migrate_attachments(conn):
    """Older databases had CHECK(owner_type IN ('BILL','TXN')). Rebuild the table without it."""
    row = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'attachments'"
    ).fetchone()
    if row and row["sql"] and "CHECK" in row["sql"].upper():
        conn.executescript(
            """
            ALTER TABLE attachments RENAME TO attachments_old;
            CREATE TABLE attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_type TEXT NOT NULL,
                owner_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                original_name TEXT,
                added_at TEXT NOT NULL
            );
            INSERT INTO attachments (id, owner_type, owner_id, file_name, original_name, added_at)
                SELECT id, owner_type, owner_id, file_name, original_name, added_at FROM attachments_old;
            DROP TABLE attachments_old;
            CREATE INDEX IF NOT EXISTS idx_attach_owner ON attachments(owner_type, owner_id);
            """
        )


def delete_attachment_file(file_name: str):
    try:
        (ATTACH_DIR / file_name).unlink(missing_ok=True)
    except OSError:
        pass


def delete_attachments(conn, owner_type: str, owner_id: int):
    for r in get_attachments(conn, owner_type, owner_id):
        delete_attachment_file(r["file_name"])
    conn.execute("DELETE FROM attachments WHERE owner_type = ? AND owner_id = ?", (owner_type, owner_id))


def init_db():
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                account_type TEXT NOT NULL CHECK(account_type IN ('Cash', 'Bank')),
                opening_balance REAL NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS parties (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                party_type TEXT NOT NULL DEFAULT 'Hardware / Material Supplier',
                phone TEXT,
                address TEXT,
                opening_balance REAL NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS purchase_bills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bs_date TEXT NOT NULL,
                party_id INTEGER NOT NULL,
                bill_no TEXT,
                total_amount REAL NOT NULL DEFAULT 0,
                remarks TEXT,
                FOREIGN KEY (party_id) REFERENCES parties(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS purchase_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bill_id INTEGER NOT NULL,
                item_name TEXT NOT NULL,
                qty REAL NOT NULL,
                unit TEXT NOT NULL,
                rate REAL NOT NULL,
                amount REAL NOT NULL,
                FOREIGN KEY (bill_id) REFERENCES purchase_bills(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS party_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bs_date TEXT NOT NULL,
                party_id INTEGER NOT NULL,
                txn_type TEXT NOT NULL CHECK(txn_type IN ('PAYMENT', 'RECEIVED')),
                account_id INTEGER,
                payment_mode TEXT,
                reference_no TEXT,
                amount REAL NOT NULL,
                remarks TEXT,
                FOREIGN KEY (party_id) REFERENCES parties(id) ON DELETE CASCADE,
                FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS payment_allocations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                txn_id INTEGER NOT NULL,
                bill_id INTEGER NOT NULL,
                allocated_amount REAL NOT NULL,
                FOREIGN KEY (txn_id) REFERENCES party_transactions(id) ON DELETE CASCADE,
                FOREIGN KEY (bill_id) REFERENCES purchase_bills(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS cash_bank_txns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bs_date TEXT NOT NULL,
                account_id INTEGER NOT NULL,
                flow_type TEXT NOT NULL CHECK(flow_type IN ('IN', 'OUT')),
                category TEXT NOT NULL,
                reference_id INTEGER,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS site_supervisors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                site_name TEXT,
                phone TEXT,
                role TEXT NOT NULL DEFAULT 'Site Supervisor',
                monthly_salary REAL NOT NULL DEFAULT 0,
                opening_balance REAL NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS site_petty_cash (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bs_date TEXT NOT NULL,
                supervisor_id INTEGER NOT NULL,
                entry_type TEXT NOT NULL CHECK(entry_type IN ('ADVANCE_GIVEN', 'EXPENSE_SPENT', 'CASH_RETURNED')),
                account_id INTEGER,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                FOREIGN KEY (supervisor_id) REFERENCES site_supervisors(id) ON DELETE CASCADE,
                FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS mistri_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bs_date TEXT NOT NULL,
                party_id INTEGER NOT NULL,
                entry_type TEXT NOT NULL CHECK(entry_type IN ('WORK_MEASURED', 'ADVANCE_PAID')),
                site_name TEXT,
                work_description TEXT NOT NULL,
                qty REAL NOT NULL DEFAULT 0,
                unit TEXT,
                rate REAL NOT NULL DEFAULT 0,
                amount REAL NOT NULL,
                account_id INTEGER,
                remarks TEXT,
                FOREIGN KEY (party_id) REFERENCES parties(id) ON DELETE CASCADE,
                FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS employee_txns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bs_date TEXT NOT NULL,
                employee_id INTEGER NOT NULL,
                txn_type TEXT NOT NULL,  -- SALARY_EARNED, SALARY_PAID, ADVANCE_PAID, DEDUCTION
                account_id INTEGER,
                reference_no TEXT,
                description TEXT,
                amount REAL NOT NULL,
                FOREIGN KEY (employee_id) REFERENCES site_supervisors(id) ON DELETE CASCADE,
                FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_type TEXT NOT NULL,  -- BILL, TXN, CASH, PETTY, MISTRI
                owner_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                original_name TEXT,
                added_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_attach_owner ON attachments(owner_type, owner_id);

            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                action TEXT NOT NULL,
                table_name TEXT NOT NULL,
                record_id INTEGER,
                details TEXT NOT NULL
            );
            """
        )

        _migrate_employees(conn)
        _migrate_attachments(conn)

        # Seed default Office Cash & Bank accounts if empty
        count = conn.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO accounts (name, account_type, opening_balance) VALUES (?, ?, ?)",
                [
                    ("Office Petty Cash", "Cash", 0.0),
                    ("Agricultural Development Bank Limited (ADBL)", "Bank", 0.0),
                ],
            )