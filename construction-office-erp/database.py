import sqlite3
import sys
from datetime import datetime
from pathlib import Path

if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).parent
else:
    APP_DIR = Path(__file__).parent

DB_PATH = APP_DIR / "construction_ledger_pro.db"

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
                phone TEXT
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

        # Seed default Office Cash & Bank accounts if empty
        count = conn.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO accounts (name, account_type, opening_balance) VALUES (?, ?, ?)",
                [
                    ("Office Petty Cash", "Cash", 0.0),
                    ("Nabil Bank (Current A/C)", "Bank", 0.0),
                    ("NIC Asia Bank", "Bank", 0.0),
                ],
            )