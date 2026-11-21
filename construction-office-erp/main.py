import shutil
import sys

from pathlib import Path
import nepali_datetime
import openpyxl
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QColor, QFont, QDesktopServices, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from database import (
    ATTACH_DIR,
    DB_PATH,
    get_connection,
    init_db,
    log_audit,
    save_attachment,
    get_attachments,
    delete_attachment_file,
    delete_attachments,
)

IMG_FILTER = "Images / PDF (*.png *.jpg *.jpeg *.bmp *.webp *.pdf)"


def today_bs() -> str:
    return nepali_datetime.date.today().strftime("%Y-%m-%d")


# ======================================================================
# ATTACHMENT VIEWER DIALOG (bill images / bank statement images)
# ======================================================================
class AttachmentDialog(QDialog):
    def __init__(self, parent, owner_type: str, owner_id: int, title: str):
        super().__init__(parent)
        self.owner_type = owner_type
        self.owner_id = owner_id
        self.setWindowTitle(title)
        self.resize(820, 580)

        root = QVBoxLayout(self)
        body = QHBoxLayout()
        self.file_list = QListWidget()
        self.file_list.setMaximumWidth(240)
        self.file_list.currentRowChanged.connect(self._show_preview)
        self.file_list.itemDoubleClicked.connect(lambda _i: self._open_external())
        self.preview = QLabel("No attachment yet.")
        self.preview.setAlignment(Qt.AlignCenter)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.preview)
        body.addWidget(self.file_list, 1)
        body.addWidget(scroll, 3)
        root.addLayout(body)

        btns = QHBoxLayout()
        add_btn = QPushButton("Add Image / PDF")
        add_btn.clicked.connect(self._add)
        open_btn = QPushButton("Open Full Size")
        open_btn.clicked.connect(self._open_external)
        rm_btn = QPushButton("Remove Selected")
        rm_btn.clicked.connect(self._remove)
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        for b in (add_btn, open_btn, rm_btn):
            btns.addWidget(b)
        btns.addStretch()
        btns.addWidget(close_btn)
        root.addLayout(btns)
        self._reload()

    def _table_name(self):
        return "purchase_bills" if self.owner_type == "BILL" else "party_transactions"

    def _reload(self):
        self.file_list.clear()
        with get_connection() as conn:
            rows = get_attachments(conn, self.owner_type, self.owner_id)
        for r in rows:
            it = QListWidgetItem(r["original_name"] or r["file_name"])
            it.setData(Qt.UserRole, r["id"])
            it.setData(Qt.UserRole + 1, r["file_name"])
            self.file_list.addItem(it)
        if rows:
            self.file_list.setCurrentRow(0)
        else:
            self.preview.setPixmap(QPixmap())
            self.preview.setText("No attachment yet.")

    def _current_path(self):
        it = self.file_list.currentItem()
        return (ATTACH_DIR / it.data(Qt.UserRole + 1)) if it else None

    def _show_preview(self, row: int):
        path = self._current_path()
        if row < 0 or not path:
            return
        pix = QPixmap(str(path))
        if pix.isNull():
            self.preview.setPixmap(QPixmap())
            self.preview.setText("Preview not available (e.g. PDF).\nDouble-click to open.")
        else:
            self.preview.setPixmap(pix.scaledToWidth(min(pix.width(), 520), Qt.SmoothTransformation))

    def _open_external(self):
        path = self._current_path()
        if path and path.exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def _add(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Select Image(s)", "", IMG_FILTER)
        if not files:
            return
        with get_connection() as conn:
            for f in files:
                save_attachment(conn, self.owner_type, self.owner_id, f)
            log_audit(conn, "ATTACH", self._table_name(), self.owner_id, f"Attached {len(files)} file(s)")
        self._reload()

    def _remove(self):
        it = self.file_list.currentItem()
        if not it:
            return
        if QMessageBox.question(self, "Remove", f"Remove '{it.text()}'?") != QMessageBox.Yes:
            return
        with get_connection() as conn:
            conn.execute("DELETE FROM attachments WHERE id = ?", (it.data(Qt.UserRole),))
            log_audit(conn, "DETACH", self._table_name(), self.owner_id, f"Removed {it.text()}")
        delete_attachment_file(it.data(Qt.UserRole + 1))
        self._reload()


class ConstructionLedgerProApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(
            "Construction Office Internal Ledger, Site Petty Cash & Mistri ERP (Internal Use Only)"
        )
        self.resize(1340, 820)

        # Files picked on the forms, saved when the bill / payment is saved
        self.pending_bill_files = []
        self.pending_pay_files = []
        self.pending_paynow_files = []

        central = QWidget()
        root_layout = QVBoxLayout(central)
        self.setCentralWidget(central)

        # Top Bar: Office Name (for PDF Header) + One-Click Backup
        top_bar = QHBoxLayout()
        top_bar.addWidget(QLabel("Office Name (for PDF Header):"))
        self.office_name_input = QLineEdit("Shreekhandpur Nirman Sewa Pvt. Ltd.")
        self.office_name_input.setMinimumWidth(340)
        top_bar.addWidget(self.office_name_input)
        top_bar.addStretch()

        backup_btn = QPushButton("One-Click Daily Backup (.db + images)")
        backup_btn.setStyleSheet("background-color: #0D6EFD; color: white; font-weight: bold; padding: 6px 14px;")
        backup_btn.clicked.connect(self.backup_database)
        top_bar.addWidget(backup_btn)
        root_layout.addLayout(top_bar)

        self.tabs = QTabWidget()
        root_layout.addWidget(self.tabs)

        self.tabs.addTab(self._build_purchase_payment_tab(), "1. Purchases && Bill-by-Bill Payments")
        self.tabs.addTab(self._build_party_ledger_tab(), "2. Party Ledger && Item Rate Search")
        self.tabs.addTab(self._build_cash_bank_tab(), "3. Cash && Bank Book")
        self.tabs.addTab(self._build_site_petty_cash_tab(), "4. Site Supervisor Petty Cash")
        self.tabs.addTab(self._build_mistri_tab(), "5. Mistri / Labor Measurement Ledger")
        self.tabs.addTab(self._build_audit_tab(), "6. Audit Log")
        self.refresh_all()

    # ==================================================================
    # ATTACHMENT HELPERS
    # ==================================================================
    def _open_attachments(self, owner_type: str, owner_id: int, title: str):
        AttachmentDialog(self, owner_type, owner_id, title).exec()
        self.refresh_all()

    def _pick_files(self, target: list, label: QLabel, title: str):
        files, _ = QFileDialog.getOpenFileNames(self, title, "", IMG_FILTER)
        if files:
            target.extend(files)
            label.setText(f"📎 {len(target)} file(s) attached")

    # ==================================================================
    # ONE-CLICK BACKUP
    # ==================================================================
    def backup_database(self):
        default_name = f"Backup_ConstructionLedger_{today_bs()}.db"
        dest_path, _ = QFileDialog.getSaveFileName(
            self, "Save Database Backup", default_name, "SQLite Backup (*.db)"
        )
        if not dest_path:
            return
        try:
            shutil.copy2(DB_PATH, Path(dest_path))
            msg = f"Database safely backed up to:\n{dest_path}"
            if ATTACH_DIR.exists() and any(ATTACH_DIR.iterdir()):
                att_dest = Path(dest_path).with_suffix("")
                att_dest = att_dest.parent / (att_dest.name + "_attachments")
                shutil.copytree(ATTACH_DIR, att_dest, dirs_exist_ok=True)
                msg += f"\n\nImages / statements copied to:\n{att_dest}"
            QMessageBox.information(self, "Backup Successful", msg)
        except Exception as exc:
            QMessageBox.critical(self, "Backup Failed", str(exc))

    # ==================================================================
    # TAB 1: MULTI-ITEM PURCHASES & BILL-BY-BILL PAYMENTS (FIFO / MANUAL)
    # ==================================================================
    def _build_purchase_payment_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Quick Add Party Row
        party_bar = QGroupBox("Quick Add Hardware Store / Seller / Mistri")
        p_row = QHBoxLayout(party_bar)
        self.new_p_name = QLineEdit()
        self.new_p_name.setPlaceholderText("Party / Hardware Name")
        self.new_p_type = QComboBox()
        self.new_p_type.addItems(
            ["Hardware / Material Supplier", "Mistri / Labor Contractor", "Transport / Tipper", "Equipment Rental"]
        )
        self.new_p_phone = QLineEdit()
        self.new_p_phone.setPlaceholderText("Phone")
        self.new_p_opening = QDoubleSpinBox()
        self.new_p_opening.setRange(-100_000_000, 100_000_000)
        self.new_p_opening.setPrefix("Opening NPR ")
        self.new_p_opening.setToolTip("+ve = Left to Pay | -ve = Advance Given")
        add_p_btn = QPushButton("Add Party")
        add_p_btn.clicked.connect(self.add_party)

        for w in [self.new_p_name, self.new_p_type, self.new_p_phone, self.new_p_opening, add_p_btn]:
            p_row.addWidget(w)
        layout.addWidget(party_bar)

        # Split Forms: Left = Multi-Item Purchase Bill | Right = Payment / Receipt Allocation
        split = QHBoxLayout()

        # Left: Multi-Item Purchase Bill
        pur_box = QGroupBox("A. Record Multi-Item Purchase Bill")
        pur_v = QVBoxLayout(pur_box)
        top_f = QHBoxLayout()
        self.pur_date = QLineEdit(today_bs())
        self.pur_date.setMaximumWidth(105)
        self.pur_party = QComboBox()
        self.pur_bill_no = QLineEdit()
        self.pur_bill_no.setPlaceholderText("Bill / Challan No.")
        self.pur_remarks = QLineEdit()
        self.pur_remarks.setPlaceholderText("Site / Note")
        top_f.addWidget(QLabel("BS Date:"))
        top_f.addWidget(self.pur_date)
        top_f.addWidget(QLabel("Seller:"))
        top_f.addWidget(self.pur_party)
        top_f.addWidget(self.pur_bill_no)
        top_f.addWidget(self.pur_remarks)
        pur_v.addLayout(top_f)

        # Line items mini-table
        self.items_entry_table = QTableWidget(0, 5)
        self.items_entry_table.setHorizontalHeaderLabels(["Item Name", "Qty", "Unit", "Rate (NPR)", "Amount (NPR)"])
        self.items_entry_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.items_entry_table.setMaximumHeight(145)
        self.items_entry_table.cellChanged.connect(self._recalc_item_rows)
        pur_v.addWidget(self.items_entry_table)
        self._add_blank_item_row()

        item_btn_row = QHBoxLayout()
        add_row_btn = QPushButton("+ Add Item Row")
        add_row_btn.clicked.connect(self._add_blank_item_row)
        del_row_btn = QPushButton("- Remove Row")
        del_row_btn.clicked.connect(self._remove_selected_item_row)
        self.bill_total_lbl = QLabel("Bill Total: NPR 0.00")
        self.bill_total_lbl.setStyleSheet("font-weight: bold; font-size: 13px;")
        item_btn_row.addWidget(add_row_btn)
        item_btn_row.addWidget(del_row_btn)
        item_btn_row.addStretch()
        item_btn_row.addWidget(self.bill_total_lbl)
        pur_v.addLayout(item_btn_row)

        # Optional Immediate Payment on this bill
        imm_row = QHBoxLayout()
        self.pur_paid_now = QDoubleSpinBox()
        self.pur_paid_now.setRange(0, 500_000_000)
        self.pur_paid_now.setPrefix("Paid Now NPR ")
        self.pur_paid_now.setToolTip("Leave 0 if this is only a bill and nothing was paid yet")
        self.pur_account = QComboBox()
        self.pur_account.setEnabled(False)
        self.pur_account_lbl = QLabel("Paid From:")
        self.pur_account_lbl.setEnabled(False)
        self.pur_paid_now.valueChanged.connect(
            lambda v: (self.pur_account.setEnabled(v > 0), self.pur_account_lbl.setEnabled(v > 0))
        )
        save_bill_btn = QPushButton("Save Purchase Bill")
        save_bill_btn.setStyleSheet("font-weight: bold;")
        save_bill_btn.clicked.connect(self.save_purchase_bill)
        imm_row.addWidget(self.pur_paid_now)
        imm_row.addWidget(self.pur_account_lbl)
        imm_row.addWidget(self.pur_account)
        imm_row.addWidget(save_bill_btn)
        pur_v.addLayout(imm_row)

        # Attach bill image(s) + bank slip for the "Paid Now" amount
        att_row = QHBoxLayout()
        attach_bill_btn = QPushButton("📎 Attach Bill Image")
        self.bill_attach_lbl = QLabel("No image attached")
        attach_bill_btn.clicked.connect(
            lambda: self._pick_files(self.pending_bill_files, self.bill_attach_lbl, "Select Bill Image(s)")
        )
        self.attach_slip_btn = QPushButton("📎 Attach Bank Slip (for Paid Now)")
        self.slip_attach_lbl = QLabel("No slip attached")
        self.attach_slip_btn.setEnabled(False)
        self.attach_slip_btn.clicked.connect(
            lambda: self._pick_files(
                self.pending_paynow_files, self.slip_attach_lbl, "Select Bank Statement / Slip Image(s)"
            )
        )
        self.pur_paid_now.valueChanged.connect(lambda v: self.attach_slip_btn.setEnabled(v > 0))
        att_row.addWidget(attach_bill_btn)
        att_row.addWidget(self.bill_attach_lbl)
        att_row.addWidget(self.attach_slip_btn)
        att_row.addWidget(self.slip_attach_lbl)
        att_row.addStretch()
        pur_v.addLayout(att_row)

        # Right: Payment / Receipt with FIFO or Specific Bill Allocation
        pay_box = QGroupBox("B. Record Payment Made / Money Received (Bill-by-Bill)")
        pay_f = QFormLayout(pay_box)
        self.pay_date = QLineEdit(today_bs())
        self.pay_party = QComboBox()
        self.pay_party.currentIndexChanged.connect(self._refresh_unpaid_bills_combo)
        self.pay_type = QComboBox()
        self.pay_type.addItems(
            [
                "PAYMENT MADE (We Paid Seller)",
                "MONEY RECEIVED (Refund / Advance Back)",
            ]
        )
        self.pay_alloc_mode = QComboBox()
        self.pay_alloc_mode.addItems(
            [
                "FIFO (Auto-Clear Oldest Unpaid Bills First)",
                "Specific Bill (Link to Chosen Bill Below)",
                "General Account Advance (No Specific Bill)",
            ]
        )
        self.pay_target_bill = QComboBox()
        self.pay_amount = QDoubleSpinBox()
        self.pay_amount.setRange(0.01, 500_000_000)
        self.pay_amount.setPrefix("NPR ")
        self.pay_account = QComboBox()
        self.pay_ref = QLineEdit()
        self.pay_ref.setPlaceholderText("Cheque No. / ConnectIPS Ref")
        self.pay_note = QLineEdit()
        self.pay_note.setPlaceholderText("Remarks")

        save_pay_btn = QPushButton("Save Payment & Update Bill Balances")
        save_pay_btn.setStyleSheet("font-weight: bold;")
        save_pay_btn.clicked.connect(self.save_party_payment)

        pay_f.addRow("BS Date:", self.pay_date)
        pay_f.addRow("Party / Hardware:", self.pay_party)
        pay_f.addRow("Type:", self.pay_type)
        pay_f.addRow("Allocation Method:", self.pay_alloc_mode)
        pay_f.addRow("Specific Unpaid Bill:", self.pay_target_bill)
        pay_f.addRow("Amount:", self.pay_amount)
        pay_f.addRow("Cash / Bank Account:", self.pay_account)
        pay_f.addRow("Cheque / Ref No.:", self.pay_ref)
        pay_f.addRow("Remarks:", self.pay_note)

        # Attach bank statement / voucher image(s)
        pay_att = QWidget()
        pay_att_l = QHBoxLayout(pay_att)
        pay_att_l.setContentsMargins(0, 0, 0, 0)
        attach_pay_btn = QPushButton("📎 Attach")
        self.pay_attach_lbl = QLabel("No image attached")
        attach_pay_btn.clicked.connect(
            lambda: self._pick_files(
                self.pending_pay_files, self.pay_attach_lbl, "Select Bank Statement / Voucher Image(s)"
            )
        )
        pay_att_l.addWidget(attach_pay_btn)
        pay_att_l.addWidget(self.pay_attach_lbl)
        pay_f.addRow("Bank Statement / Voucher:", pay_att)

        pay_f.addRow("", save_pay_btn)

        split.addWidget(pur_box, 3)
        split.addWidget(pay_box, 2)
        layout.addLayout(split)

        # Bottom Table: Bill-by-Bill Status (Right-click for View Items / Edit / Delete)
        layout.addWidget(
            QLabel(
                "Purchase Bills Tracker (Double-click to view bill images. Right-click any bill to View Items, Edit, or Delete):"
            )
        )
        self.bills_table = QTableWidget(0, 9)
        self.bills_table.setHorizontalHeaderLabels(
            [
                "Bill ID",
                "BS Date",
                "Hardware / Seller",
                "Bill No.",
                "Items Summary",
                "Total Bill",
                "Paid (Allocated)",
                "Left on This Bill",
                "Image",
            ]
        )
        self.bills_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.bills_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.bills_table.customContextMenuRequested.connect(self._bills_context_menu)
        self.bills_table.cellDoubleClicked.connect(
            lambda r, _c: self._open_attachments(
                "BILL",
                int(self.bills_table.item(r, 0).text()),
                f"Bill #{self.bills_table.item(r, 0).text()} Images",
            )
        )
        layout.addWidget(self.bills_table)
        return widget

    def _add_blank_item_row(self):
        self.items_entry_table.blockSignals(True)
        r = self.items_entry_table.rowCount()
        self.items_entry_table.insertRow(r)
        defaults = ["", "1", "Bags", "0", "0.00"]
        for c, val in enumerate(defaults):
            item = QTableWidgetItem(val)
            if c == 4:
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
            self.items_entry_table.setItem(r, c, item)
        self.items_entry_table.blockSignals(False)

    def _remove_selected_item_row(self):
        row = self.items_entry_table.currentRow()
        if row >= 0 and self.items_entry_table.rowCount() > 1:
            self.items_entry_table.removeRow(row)
            self._recalc_item_rows()

    def _recalc_item_rows(self):
        self.items_entry_table.blockSignals(True)
        total = 0.0
        for r in range(self.items_entry_table.rowCount()):
            try:
                qty = float(self.items_entry_table.item(r, 1).text() or 0)
            except ValueError:
                qty = 0.0
            try:
                rate = float(self.items_entry_table.item(r, 3).text() or 0)
            except ValueError:
                rate = 0.0
            amt = round(qty * rate, 2)
            total = round(total + amt, 2)
            self.items_entry_table.item(r, 4).setText(f"{amt:.2f}")
        self.bill_total_lbl.setText(f"Bill Total: NPR {total:,.2f}")
        self.items_entry_table.blockSignals(False)

    def add_party(self):
        name = self.new_p_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing Name", "Enter Party / Hardware name.")
            return
        try:
            with get_connection() as conn:
                cur = conn.execute(
                    "INSERT INTO parties (name, party_type, phone, opening_balance) VALUES (?, ?, ?, ?)",
                    (name, self.new_p_type.currentText(), self.new_p_phone.text().strip(), self.new_p_opening.value()),
                )
                log_audit(conn, "CREATE", "parties", cur.lastrowid, f"Added party: {name}")
            self.new_p_name.clear()
            self.new_p_phone.clear()
            self.new_p_opening.setValue(0)
            self.refresh_all()
        except Exception as exc:
            QMessageBox.critical(self, "Error", str(exc))

    def save_purchase_bill(self):
        if self.pur_party.count() == 0:
            QMessageBox.warning(self, "No Party", "Add a Hardware / Seller first.")
            return
        items = []
        total_bill = 0.0
        for r in range(self.items_entry_table.rowCount()):
            name = (self.items_entry_table.item(r, 0).text() or "").strip()
            if not name:
                continue
            try:
                qty = float(self.items_entry_table.item(r, 1).text() or 0)
                unit = (self.items_entry_table.item(r, 2).text() or "Nos").strip()
                rate = float(self.items_entry_table.item(r, 3).text() or 0)
            except ValueError:
                QMessageBox.warning(self, "Invalid Number", f"Check Qty/Rate on row {r + 1}.")
                return
            amt = round(qty * rate, 2)
            if amt <= 0:
                continue
            items.append((name, qty, unit, rate, amt))
            total_bill = round(total_bill + amt, 2)

        if not items or total_bill <= 0:
            QMessageBox.warning(self, "Empty Bill", "Enter at least one valid item with Qty & Rate > 0.")
            return

        party_id = self.pur_party.currentData()
        bs_dt = self.pur_date.text().strip()
        bill_no = self.pur_bill_no.text().strip()
        remarks = self.pur_remarks.text().strip()
        paid_now = self.pur_paid_now.value()
        account_id = self.pur_account.currentData()

        with get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO purchase_bills (bs_date, party_id, bill_no, total_amount, remarks) VALUES (?, ?, ?, ?, ?)",
                (bs_dt, party_id, bill_no, total_bill, remarks),
            )
            bill_id = cur.lastrowid
            for f in self.pending_bill_files:
                save_attachment(conn, "BILL", bill_id, f)
            for it in items:
                conn.execute(
                    "INSERT INTO purchase_items (bill_id, item_name, qty, unit, rate, amount) VALUES (?, ?, ?, ?, ?, ?)",
                    (bill_id, *it),
                )
            log_audit(conn, "CREATE", "purchase_bills", bill_id, f"Bill {bill_no} NPR {total_bill:,.2f}")

            if paid_now > 0:
                t_cur = conn.execute(
                    """
                    INSERT INTO party_transactions (bs_date, party_id, txn_type, account_id, payment_mode, reference_no, amount, remarks)
                    VALUES (?, ?, 'PAYMENT', ?, 'Cash/Bank', ?, ?, ?)
                    """,
                    (bs_dt, party_id, account_id, bill_no, paid_now, f"Paid at purchase (Bill {bill_no})"),
                )
                txn_id = t_cur.lastrowid
                for f in self.pending_paynow_files:
                    save_attachment(conn, "TXN", txn_id, f)
                alloc = min(paid_now, total_bill)
                conn.execute(
                    "INSERT INTO payment_allocations (txn_id, bill_id, allocated_amount) VALUES (?, ?, ?)",
                    (txn_id, bill_id, alloc),
                )
                if account_id:
                    conn.execute(
                        """
                        INSERT INTO cash_bank_txns (bs_date, account_id, flow_type, category, reference_id, description, amount)
                        VALUES (?, ?, 'OUT', 'Party Payment', ?, ?, ?)
                        """,
                        (bs_dt, account_id, txn_id, f"Paid {self.pur_party.currentText()} (Bill {bill_no})", paid_now),
                    )

        self.pur_bill_no.clear()
        self.pending_bill_files = []
        self.bill_attach_lbl.setText("No image attached")
        self.pending_paynow_files = []
        self.slip_attach_lbl.setText("No slip attached")
        self.pur_remarks.clear()
        self.pur_paid_now.setValue(0)
        self.items_entry_table.setRowCount(0)
        self._add_blank_item_row()
        self.bill_total_lbl.setText("Bill Total: NPR 0.00")
        self.refresh_all()

    def _get_unpaid_bills_for_party(self, conn, party_id: int):
        rows = conn.execute(
            """
            SELECT pb.id, pb.bs_date, pb.bill_no, pb.total_amount,
                   COALESCE(SUM(pa.allocated_amount), 0) AS paid_amt
            FROM purchase_bills pb
            LEFT JOIN payment_allocations pa ON pa.bill_id = pb.id
            WHERE pb.party_id = ?
            GROUP BY pb.id
            HAVING ROUND(pb.total_amount - paid_amt, 2) > 0
            ORDER BY pb.bs_date ASC, pb.id ASC
            """,
            (party_id,),
        ).fetchall()
        return rows

    def _refresh_unpaid_bills_combo(self):
        self.pay_target_bill.clear()
        party_id = self.pay_party.currentData()
        if not party_id:
            return
        with get_connection() as conn:
            unpaid = self._get_unpaid_bills_for_party(conn, party_id)
            for b in unpaid:
                due = round(b["total_amount"] - b["paid_amt"], 2)
                self.pay_target_bill.addItem(
                    f"Bill #{b['id']} ({b['bill_no'] or 'NoRef'}) | {b['bs_date']} | Due: NPR {due:,.2f}",
                    b["id"],
                )

    def save_party_payment(self):
        if self.pay_party.count() == 0:
            return
        amt = self.pay_amount.value()
        if amt <= 0:
            QMessageBox.warning(self, "Invalid Amount", "Enter amount > 0.")
            return

        party_id = self.pay_party.currentData()
        party_name = self.pay_party.currentText()
        bs_dt = self.pay_date.text().strip()
        is_payment = self.pay_type.currentIndex() == 0
        txn_type = "PAYMENT" if is_payment else "RECEIVED"
        account_id = self.pay_account.currentData()
        ref = self.pay_ref.text().strip()
        note = self.pay_note.text().strip() or ("Payment to party" if is_payment else "Refund/Receipt from party")
        alloc_mode = self.pay_alloc_mode.currentIndex()

        with get_connection() as conn:
            cur = conn.execute(
                """
                INSERT INTO party_transactions (bs_date, party_id, txn_type, account_id, payment_mode, reference_no, amount, remarks)
                VALUES (?, ?, ?, ?, 'Cash/Bank', ?, ?, ?)
                """,
                (bs_dt, party_id, txn_type, account_id, ref, amt, note),
            )
            txn_id = cur.lastrowid
            for f in self.pending_pay_files:
                save_attachment(conn, "TXN", txn_id, f)

            # Allocate payment to bills (FIFO or Manual)
            if is_payment:
                remaining = amt
                if alloc_mode == 0:  # FIFO
                    unpaid_bills = self._get_unpaid_bills_for_party(conn, party_id)
                    for b in unpaid_bills:
                        if remaining <= 0:
                            break
                        due = round(b["total_amount"] - b["paid_amt"], 2)
                        alloc = min(remaining, due)
                        conn.execute(
                            "INSERT INTO payment_allocations (txn_id, bill_id, allocated_amount) VALUES (?, ?, ?)",
                            (txn_id, b["id"], alloc),
                        )
                        remaining = round(remaining - alloc, 2)
                elif alloc_mode == 1 and self.pay_target_bill.count() > 0:
                    target_bill_id = self.pay_target_bill.currentData()
                    b = conn.execute(
                        """
                        SELECT pb.total_amount, COALESCE(SUM(pa.allocated_amount), 0) AS paid_amt
                        FROM purchase_bills pb LEFT JOIN payment_allocations pa ON pa.bill_id = pb.id
                        WHERE pb.id = ? GROUP BY pb.id
                        """,
                        (target_bill_id,),
                    ).fetchone()
                    if b:
                        due = round(b["total_amount"] - b["paid_amt"], 2)
                        alloc = min(amt, max(0.0, due))
                        if alloc > 0:
                            conn.execute(
                                "INSERT INTO payment_allocations (txn_id, bill_id, allocated_amount) VALUES (?, ?, ?)",
                                (txn_id, target_bill_id, alloc),
                            )

            # Update Cash / Bank Book
            if account_id:
                flow = "OUT" if is_payment else "IN"
                conn.execute(
                    """
                    INSERT INTO cash_bank_txns (bs_date, account_id, flow_type, category, reference_id, description, amount)
                    VALUES (?, ?, ?, 'Party Ledger', ?, ?, ?)
                    """,
                    (bs_dt, account_id, flow, txn_id, f"{txn_type}: {party_name} ({note})", amt),
                )

            log_audit(conn, "CREATE", "party_transactions", txn_id, f"{txn_type} NPR {amt:,.2f} ({party_name})")

        self.pay_amount.setValue(0)
        self.pay_ref.clear()
        self.pay_note.clear()
        self.pending_pay_files = []
        self.pay_attach_lbl.setText("No image attached")
        self.refresh_all()

    def _bills_context_menu(self, pos):
        row = self.bills_table.rowAt(pos.y())
        if row < 0:
            return
        bill_id = int(self.bills_table.item(row, 0).text())
        menu = QMenu(self)
        img_act = QAction("View / Attach Bill Image", self)
        view_act = QAction("View Line Items in This Bill", self)
        edit_act = QAction("Edit Bill Date / Bill No.", self)
        del_act = QAction("Delete Purchase Bill", self)
        img_act.triggered.connect(lambda: self._open_attachments("BILL", bill_id, f"Bill #{bill_id} Images"))
        view_act.triggered.connect(lambda: self._view_bill_items(bill_id))
        edit_act.triggered.connect(lambda: self._edit_bill(bill_id))
        del_act.triggered.connect(lambda: self._delete_bill(bill_id))
        menu.addAction(img_act)
        menu.addAction(view_act)
        menu.addAction(edit_act)
        menu.addAction(del_act)
        menu.exec(self.bills_table.viewport().mapToGlobal(pos))

    def _view_bill_items(self, bill_id: int):
        with get_connection() as conn:
            items = conn.execute(
                "SELECT item_name, qty, unit, rate, amount FROM purchase_items WHERE bill_id = ?", (bill_id,)
            ).fetchall()
        lines = [f"• {i['item_name']}: {i['qty']} {i['unit']} @ NPR {i['rate']:,.2f} = NPR {i['amount']:,.2f}" for i in items]
        QMessageBox.information(self, f"Bill #{bill_id} Item Breakdown", "\n".join(lines) or "No items.")

    def _edit_bill(self, bill_id: int):
        with get_connection() as conn:
            b = conn.execute("SELECT * FROM purchase_bills WHERE id = ?", (bill_id,)).fetchone()
        if not b:
            return
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Edit Bill #{bill_id}")
        f = QFormLayout(dlg)
        dt_in = QLineEdit(b["bs_date"])
        bno_in = QLineEdit(b["bill_no"] or "")
        rem_in = QLineEdit(b["remarks"] or "")
        f.addRow("BS Date:", dt_in)
        f.addRow("Bill No.:", bno_in)
        f.addRow("Remarks:", rem_in)
        btns = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        f.addRow(btns)
        if dlg.exec() == QDialog.Accepted:
            with get_connection() as conn:
                conn.execute(
                    "UPDATE purchase_bills SET bs_date = ?, bill_no = ?, remarks = ? WHERE id = ?",
                    (dt_in.text().strip(), bno_in.text().strip(), rem_in.text().strip(), bill_id),
                )
                log_audit(conn, "EDIT", "purchase_bills", bill_id, f"Updated Bill #{bill_id} to {bno_in.text()}")
            self.refresh_all()

    def _delete_bill(self, bill_id: int):
        reply = QMessageBox.question(
            self, "Confirm Delete", f"Delete Purchase Bill #{bill_id} (and its images) and recalculate party balances?"
        )
        if reply == QMessageBox.Yes:
            with get_connection() as conn:
                delete_attachments(conn, "BILL", bill_id)
                conn.execute("DELETE FROM purchase_bills WHERE id = ?", (bill_id,))
                log_audit(conn, "DELETE", "purchase_bills", bill_id, f"Deleted Purchase Bill #{bill_id}")
            self.refresh_all()

    # ==================================================================
    # TAB 2: PARTY LEDGER, FILTERS, ITEM PRICE HISTORY & A4 PDF EXPORT
    # ==================================================================
    def _build_party_ledger_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        top_hdr = QHBoxLayout()
        top_hdr.addWidget(QLabel("All Parties Summary (Click any party to view statement, right-click to Edit/Merge/Delete):"))
        self.only_due_chk = QCheckBox("Show Only Parties With Balance Left to Pay")
        self.only_due_chk.stateChanged.connect(self.refresh_all)
        top_hdr.addStretch()
        top_hdr.addWidget(self.only_due_chk)
        layout.addLayout(top_hdr)

        self.parties_summary_table = QTableWidget(0, 6)
        self.parties_summary_table.setHorizontalHeaderLabels(
            ["Party / Hardware Name", "Type", "Total Purchased (Dr)", "Total Paid (Cr)", "Net Balance", "Status"]
        )
        self.parties_summary_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.parties_summary_table.setMaximumHeight(195)
        self.parties_summary_table.cellClicked.connect(self._on_party_summary_clicked)
        self.parties_summary_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.parties_summary_table.customContextMenuRequested.connect(self._party_summary_context_menu)
        layout.addWidget(self.parties_summary_table)

        # Filter & Export Bar
        f_bar = QHBoxLayout()
        self.ledger_party_combo = QComboBox()
        self.ledger_party_combo.setMinimumWidth(220)
        self.ledger_party_combo.currentIndexChanged.connect(self.refresh_party_statement)

        self.date_from = QLineEdit()
        self.date_from.setPlaceholderText("From BS (2083-04-01)")
        self.date_from.setMaximumWidth(130)
        self.date_to = QLineEdit()
        self.date_to.setPlaceholderText("To BS (2083-12-30)")
        self.date_to.setMaximumWidth(130)
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search item (e.g. 12mm steel) or Bill No...")
        self.search_box.setMinimumWidth(210)

        apply_btn = QPushButton("Filter / Search")
        apply_btn.clicked.connect(self.refresh_party_statement)

        xlsx_btn = QPushButton("Export Excel")
        xlsx_btn.clicked.connect(self.export_ledger_excel)
        pdf_btn = QPushButton("Print A4 PDF Statement")
        pdf_btn.setStyleSheet("background-color: #198754; color: white; font-weight: bold;")
        pdf_btn.clicked.connect(self.export_ledger_pdf)

        f_bar.addWidget(QLabel("Party:"))
        f_bar.addWidget(self.ledger_party_combo)
        f_bar.addWidget(self.date_from)
        f_bar.addWidget(self.date_to)
        f_bar.addWidget(self.search_box)
        f_bar.addWidget(apply_btn)
        f_bar.addStretch()
        f_bar.addWidget(xlsx_btn)
        f_bar.addWidget(pdf_btn)
        layout.addLayout(f_bar)

        self.ledger_kpi = QLabel("")
        self.ledger_kpi.setStyleSheet("font-weight: bold; font-size: 13px; padding: 4px;")
        layout.addWidget(self.ledger_kpi)

        self.statement_table = QTableWidget(0, 8)
        self.statement_table.setHorizontalHeaderLabels(
            ["Ref ID", "BS Date", "Type", "Bill / Ref", "Particulars & Item Rates", "Debit (+)", "Credit (-)", "Running Balance"]
        )
        self.statement_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.statement_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.statement_table.customContextMenuRequested.connect(self._statement_context_menu)
        layout.addWidget(self.statement_table)
        return widget

    def _on_party_summary_clicked(self, row: int, _col: int):
        name = self.parties_summary_table.item(row, 0).text()
        idx = self.ledger_party_combo.findText(name)
        if idx >= 0:
            self.ledger_party_combo.setCurrentIndex(idx)

    def _party_summary_context_menu(self, pos):
        row = self.parties_summary_table.rowAt(pos.y())
        if row < 0:
            return
        party_name = self.parties_summary_table.item(row, 0).text()
        with get_connection() as conn:
            party = conn.execute("SELECT * FROM parties WHERE name = ?", (party_name,)).fetchone()
        if not party:
            return

        menu = QMenu(self)
        edit_act = QAction("Edit Party Name / Opening Balance", self)
        merge_act = QAction("Merge Into Another Party (Fix Duplicate)", self)
        del_act = QAction("Delete Unused Party", self)

        edit_act.triggered.connect(lambda: self._edit_party(party["id"]))
        merge_act.triggered.connect(lambda: self._merge_party(party["id"], party["name"]))
        del_act.triggered.connect(lambda: self._delete_unused_party(party["id"], party["name"]))

        menu.addAction(edit_act)
        menu.addAction(merge_act)
        menu.addAction(del_act)
        menu.exec(self.parties_summary_table.viewport().mapToGlobal(pos))

    def _edit_party(self, party_id: int):
        with get_connection() as conn:
            p = conn.execute("SELECT * FROM parties WHERE id = ?", (party_id,)).fetchone()
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Edit Party: {p['name']}")
        f = QFormLayout(dlg)
        name_in = QLineEdit(p["name"])
        phone_in = QLineEdit(p["phone"] or "")
        open_in = QDoubleSpinBox()
        open_in.setRange(-100_000_000, 100_000_000)
        open_in.setValue(float(p["opening_balance"]))
        f.addRow("Party Name:", name_in)
        f.addRow("Phone:", phone_in)
        f.addRow("Opening Balance:", open_in)
        btns = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        f.addRow(btns)
        if dlg.exec() == QDialog.Accepted and name_in.text().strip():
            with get_connection() as conn:
                conn.execute(
                    "UPDATE parties SET name = ?, phone = ?, opening_balance = ? WHERE id = ?",
                    (name_in.text().strip(), phone_in.text().strip(), open_in.value(), party_id),
                )
                log_audit(conn, "EDIT", "parties", party_id, f"Updated party to {name_in.text().strip()}")
            self.refresh_all()

    def _delete_unused_party(self, party_id: int, party_name: str):
        with get_connection() as conn:
            b_cnt = conn.execute("SELECT COUNT(*) FROM purchase_bills WHERE party_id = ?", (party_id,)).fetchone()[0]
            t_cnt = conn.execute("SELECT COUNT(*) FROM party_transactions WHERE party_id = ?", (party_id,)).fetchone()[0]
            m_cnt = conn.execute("SELECT COUNT(*) FROM mistri_entries WHERE party_id = ?", (party_id,)).fetchone()[0]
            if (b_cnt + t_cnt + m_cnt) > 0:
                QMessageBox.warning(
                    self,
                    "Cannot Delete Party",
                    f"'{party_name}' has {b_cnt} bills, {t_cnt} payments, and {m_cnt} mistri entries.\n"
                    "Use 'Merge Into Another Party' instead so financial records are not lost.",
                )
                return
            if QMessageBox.question(self, "Confirm Delete", f"Delete unused party '{party_name}'?") == QMessageBox.Yes:
                conn.execute("DELETE FROM parties WHERE id = ?", (party_id,))
                log_audit(conn, "DELETE", "parties", party_id, f"Deleted unused party: {party_name}")
        self.refresh_all()

    def _merge_party(self, source_id: int, source_name: str):
        with get_connection() as conn:
            others = conn.execute("SELECT id, name FROM parties WHERE id != ? ORDER BY name", (source_id,)).fetchall()
        if not others:
            return
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Merge '{source_name}' Into...")
        f = QFormLayout(dlg)
        target_combo = QComboBox()
        for o in others:
            target_combo.addItem(o["name"], o["id"])
        f.addRow("Move all bills & payments to:", target_combo)
        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        f.addRow(btns)
        if dlg.exec() == QDialog.Accepted:
            target_id = target_combo.currentData()
            target_name = target_combo.currentText()
            with get_connection() as conn:
                src_open = conn.execute("SELECT opening_balance FROM parties WHERE id = ?", (source_id,)).fetchone()[0]
                conn.execute("UPDATE purchase_bills SET party_id = ? WHERE party_id = ?", (target_id, source_id))
                conn.execute("UPDATE party_transactions SET party_id = ? WHERE party_id = ?", (target_id, source_id))
                conn.execute("UPDATE mistri_entries SET party_id = ? WHERE party_id = ?", (target_id, source_id))
                conn.execute("UPDATE parties SET opening_balance = opening_balance + ? WHERE id = ?", (src_open, target_id))
                conn.execute("DELETE FROM parties WHERE id = ?", (source_id,))
                log_audit(conn, "MERGE", "parties", target_id, f"Merged '{source_name}' into '{target_name}'")
            self.refresh_all()

    def _compute_party_statement(self, party_id: int, dt_from: str = "", dt_to: str = "", query: str = ""):
        with get_connection() as conn:
            party = conn.execute("SELECT * FROM parties WHERE id = ?", (party_id,)).fetchone()
            if not party:
                return None, [], 0.0, 0.0, 0.0

            bills = conn.execute(
                "SELECT * FROM purchase_bills WHERE party_id = ? ORDER BY bs_date ASC, id ASC", (party_id,)
            ).fetchall()
            txns = conn.execute(
                "SELECT * FROM party_transactions WHERE party_id = ? ORDER BY bs_date ASC, id ASC", (party_id,)
            ).fetchall()
            mistri = conn.execute(
                "SELECT * FROM mistri_entries WHERE party_id = ? ORDER BY bs_date ASC, id ASC", (party_id,)
            ).fetchall()

            entries = []
            for b in bills:
                it_rows = conn.execute(
                    "SELECT item_name, qty, unit, rate FROM purchase_items WHERE bill_id = ?", (b["id"],)
                ).fetchall()
                it_summary = "; ".join([f"{i['item_name']} ({i['qty']}{i['unit']}@{i['rate']})" for i in it_rows])
                entries.append(
                    {
                        "ref_id": f"BILL-{b['id']}",
                        "bs_date": b["bs_date"],
                        "type": "PURCHASE",
                        "bill_no": b["bill_no"] or "-",
                        "desc": it_summary or b["remarks"] or "Purchase Bill",
                        "debit": float(b["total_amount"]),
                        "credit": 0.0,
                    }
                )

            for t in txns:
                is_pay = t["txn_type"] == "PAYMENT"
                entries.append(
                    {
                        "ref_id": f"TXN-{t['id']}",
                        "bs_date": t["bs_date"],
                        "type": t["txn_type"],
                        "bill_no": t["reference_no"] or "-",
                        "desc": t["remarks"] or t["txn_type"],
                        "debit": 0.0 if is_pay else float(t["amount"]),
                        "credit": float(t["amount"]) if is_pay else 0.0,
                    }
                )

            for m in mistri:
                is_work = m["entry_type"] == "WORK_MEASURED"
                desc = (
                    f"{m['work_description']} ({m['qty']} {m['unit']} @ {m['rate']})"
                    if is_work
                    else f"Mistri Advance: {m['work_description']}"
                )
                entries.append(
                    {
                        "ref_id": f"MST-{m['id']}",
                        "bs_date": m["bs_date"],
                        "type": m["entry_type"],
                        "bill_no": m["site_name"] or "-",
                        "desc": desc,
                        "debit": float(m["amount"]) if is_work else 0.0,
                        "credit": 0.0 if is_work else float(m["amount"]),
                    }
                )

        entries.sort(key=lambda x: (x["bs_date"], 0 if x["debit"] > 0 else 1))

        opening = float(party["opening_balance"])
        running = opening
        tot_dr = opening if opening > 0 else 0.0
        tot_cr = abs(opening) if opening < 0 else 0.0
        final_rows = []

        if opening != 0 and not dt_from and not query:
            final_rows.append(
                {
                    "ref_id": "OPEN",
                    "bs_date": "Opening",
                    "type": "OPENING",
                    "bill_no": "-",
                    "desc": "Carried Forward Opening Balance",
                    "debit": opening if opening > 0 else 0.0,
                    "credit": abs(opening) if opening < 0 else 0.0,
                    "balance": running,
                }
            )

        q_lower = query.lower().strip()
        for e in entries:
            running = round(running + e["debit"] - e["credit"], 2)
            tot_dr = round(tot_dr + e["debit"], 2)
            tot_cr = round(tot_cr + e["credit"], 2)
            e["balance"] = running

            if dt_from and e["bs_date"] < dt_from:
                continue
            if dt_to and e["bs_date"] > dt_to:
                continue
            if q_lower and (q_lower not in e["desc"].lower() and q_lower not in e["bill_no"].lower()):
                continue
            final_rows.append(e)

        return party, final_rows, tot_dr, tot_cr, running

    def refresh_party_statement(self):
        party_id = self.ledger_party_combo.currentData()
        self.statement_table.setRowCount(0)
        if not party_id:
            return
        party, rows, tot_dr, tot_cr, bal = self._compute_party_statement(
            party_id, self.date_from.text().strip(), self.date_to.text().strip(), self.search_box.text()
        )
        if not party:
            return

        if bal > 0:
            st = f"LEFT TO PAY: NPR {bal:,.2f}"
            self.ledger_kpi.setStyleSheet("font-weight: bold; color: #842029;")
        elif bal < 0:
            st = f"LEFT TO RECEIVE (Advance): NPR {abs(bal):,.2f}"
            self.ledger_kpi.setStyleSheet("font-weight: bold; color: #0F5132;")
        else:
            st = "SETTLED (NPR 0.00)"
            self.ledger_kpi.setStyleSheet("font-weight: bold; color: #0F5132;")

        self.ledger_kpi.setText(f"{party['name']}  |  Purchased (Dr): {tot_dr:,.2f}  |  Paid (Cr): {tot_cr:,.2f}  |  {st}")

        for r in rows:
            idx = self.statement_table.rowCount()
            self.statement_table.insertRow(idx)
            b_val = r["balance"]
            b_str = f"{b_val:,.2f} (To Pay)" if b_val > 0 else (f"{abs(b_val):,.2f} (To Receive)" if b_val < 0 else "0.00")
            vals = [
                r["ref_id"],
                r["bs_date"],
                r["type"],
                r["bill_no"],
                r["desc"],
                f"{r['debit']:,.2f}" if r["debit"] > 0 else "-",
                f"{r['credit']:,.2f}" if r["credit"] > 0 else "-",
                b_str,
            ]
            for c, val in enumerate(vals):
                cell = QTableWidgetItem(val)
                if c == 5 and r["debit"] > 0:
                    cell.setForeground(QColor("#842029"))
                elif c == 6 and r["credit"] > 0:
                    cell.setForeground(QColor("#0F5132"))
                self.statement_table.setItem(idx, c, cell)

    def _statement_context_menu(self, pos):
        row = self.statement_table.rowAt(pos.y())
        if row < 0:
            return
        ref_id = self.statement_table.item(row, 0).text()
        menu = QMenu(self)
        if ref_id.startswith("TXN-"):
            txn_id = int(ref_id.split("-")[1])
            img_act = QAction("View / Attach Bank Statement Image", self)
            edit_act = QAction("Edit Payment / Receipt", self)
            del_act = QAction("Delete Payment / Receipt", self)
            img_act.triggered.connect(lambda: self._open_attachments("TXN", txn_id, f"Payment #{txn_id} Bank Statement"))
            edit_act.triggered.connect(lambda: self._edit_txn(txn_id))
            del_act.triggered.connect(lambda: self._delete_txn(txn_id))
            for a in (img_act, edit_act, del_act):
                menu.addAction(a)
        elif ref_id.startswith("BILL-"):
            bill_id = int(ref_id.split("-")[1])
            img_act = QAction("View / Attach Bill Image", self)
            img_act.triggered.connect(lambda: self._open_attachments("BILL", bill_id, f"Bill #{bill_id} Images"))
            menu.addAction(img_act)
        else:
            return
        menu.exec(self.statement_table.viewport().mapToGlobal(pos))

    def _edit_txn(self, txn_id: int):
        with get_connection() as conn:
            t = conn.execute("SELECT * FROM party_transactions WHERE id = ?", (txn_id,)).fetchone()
        if not t:
            return
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Edit Transaction #{txn_id}")
        f = QFormLayout(dlg)
        dt_in = QLineEdit(t["bs_date"])
        amt_in = QDoubleSpinBox()
        amt_in.setRange(0.01, 500_000_000)
        amt_in.setValue(float(t["amount"]))
        rem_in = QLineEdit(t["remarks"] or "")
        f.addRow("BS Date:", dt_in)
        f.addRow("Amount:", amt_in)
        f.addRow("Remarks:", rem_in)
        btns = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        f.addRow(btns)
        if dlg.exec() == QDialog.Accepted:
            with get_connection() as conn:
                conn.execute(
                    "UPDATE party_transactions SET bs_date = ?, amount = ?, remarks = ? WHERE id = ?",
                    (dt_in.text().strip(), amt_in.value(), rem_in.text().strip(), txn_id),
                )
                conn.execute(
                    "UPDATE cash_bank_txns SET bs_date = ?, amount = ? WHERE category = 'Party Ledger' AND reference_id = ?",
                    (dt_in.text().strip(), amt_in.value(), txn_id),
                )
                log_audit(conn, "EDIT", "party_transactions", txn_id, f"Edited Txn #{txn_id} to NPR {amt_in.value():,.2f}")
            self.refresh_all()

    def _delete_txn(self, txn_id: int):
        if QMessageBox.question(self, "Delete Entry", f"Delete Transaction #{txn_id} (and its images)?") == QMessageBox.Yes:
            with get_connection() as conn:
                delete_attachments(conn, "TXN", txn_id)
                conn.execute("DELETE FROM party_transactions WHERE id = ?", (txn_id,))
                conn.execute("DELETE FROM cash_bank_txns WHERE category = 'Party Ledger' AND reference_id = ?", (txn_id,))
                log_audit(conn, "DELETE", "party_transactions", txn_id, f"Deleted Txn #{txn_id}")
            self.refresh_all()

    def export_ledger_excel(self):
        party_id = self.ledger_party_combo.currentData()
        if not party_id:
            return
        party, rows, _, _, _ = self._compute_party_statement(
            party_id, self.date_from.text().strip(), self.date_to.text().strip(), self.search_box.text()
        )
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Excel Statement", f"Statement_{party['name'].replace(' ', '_')}.xlsx", "Excel (*.xlsx)"
        )
        if not path:
            return
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append([self.office_name_input.text().strip()])
        ws.append([f"Party Reconciliation Statement: {party['name']}", f"Printed BS: {today_bs()}"])
        ws.append(["BS Date", "Type", "Bill/Ref", "Particulars", "Debit (+)", "Credit (-)", "Balance"])
        for r in rows:
            ws.append([r["bs_date"], r["type"], r["bill_no"], r["desc"], r["debit"], r["credit"], r["balance"]])
        wb.save(path)
        QMessageBox.information(self, "Saved", f"Excel statement saved to:\n{path}")

    def export_ledger_pdf(self):
        party_id = self.ledger_party_combo.currentData()
        if not party_id:
            return
        party, rows, tot_dr, tot_cr, bal = self._compute_party_statement(
            party_id, self.date_from.text().strip(), self.date_to.text().strip(), self.search_box.text()
        )
        path, _ = QFileDialog.getSaveFileName(
            self, "Save A4 PDF Statement", f"Statement_{party['name'].replace(' ', '_')}.pdf", "PDF Files (*.pdf)"
        )
        if not path:
            return

        doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=28, leftMargin=28, topMargin=28, bottomMargin=28)
        styles = getSampleStyleSheet()
        story = [
            Paragraph(f"<b>{self.office_name_input.text().strip()}</b>", styles["Title"]),
            Paragraph(
                f"Internal Party Ledger Reconciliation Statement — <b>{party['name']}</b> (Phone: {party['phone'] or 'N/A'}) | Date (BS): {today_bs()}",
                styles["Normal"],
            ),
            Spacer(1, 10),
        ]

        table_data = [["BS Date", "Type", "Bill/Ref", "Particulars", "Debit (+)", "Credit (-)", "Balance"]]
        for r in rows:
            table_data.append(
                [
                    r["bs_date"],
                    r["type"],
                    r["bill_no"],
                    r["desc"][:45],
                    f"{r['debit']:,.2f}" if r["debit"] > 0 else "-",
                    f"{r['credit']:,.2f}" if r["credit"] > 0 else "-",
                    f"{r['balance']:,.2f}",
                ]
            )
        status_line = f"Left to Pay: NPR {bal:,.2f}" if bal >= 0 else f"Left to Receive: NPR {abs(bal):,.2f}"
        table_data.append(["", "", "", "TOTALS / CLOSING", f"{tot_dr:,.2f}", f"{tot_cr:,.2f}", status_line])

        tbl = Table(table_data, repeatRows=1)
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                    ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#F3F4F6")),
                    ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ]
            )
        )
        story.append(tbl)
        story.append(Spacer(1, 24))
        story.append(Paragraph("Prepared By: ______________________          Party Signature: ______________________", styles["Normal"]))
        doc.build(story)
        QMessageBox.information(self, "PDF Ready", f"Printable A4 PDF statement generated:\n{path}")

    # ==================================================================
    # TAB 3: CASH & BANK BOOK
    # ==================================================================
    def _build_cash_bank_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        top_row = QHBoxLayout()
        acc_box = QGroupBox("Add New Bank / Cash Account")
        af = QHBoxLayout(acc_box)
        self.acc_name = QLineEdit()
        self.acc_name.setPlaceholderText("e.g., Global IME Bank")
        self.acc_type = QComboBox()
        self.acc_type.addItems(["Bank", "Cash"])
        self.acc_open = QDoubleSpinBox()
        self.acc_open.setRange(0, 500_000_000)
        self.acc_open.setPrefix("Opening NPR ")
        add_acc_btn = QPushButton("Add Account")
        add_acc_btn.clicked.connect(self.add_account)
        for w in [self.acc_name, self.acc_type, self.acc_open, add_acc_btn]:
            af.addWidget(w)

        entry_box = QGroupBox("Record Cash/Bank Deposit (IN) or General Office Expense (OUT)")
        ef = QHBoxLayout(entry_box)
        self.cb_date = QLineEdit(today_bs())
        self.cb_date.setMaximumWidth(100)
        self.cb_account = QComboBox()
        self.cb_flow = QComboBox()
        self.cb_flow.addItems(["IN (Client Receipt / Capital Deposit)", "OUT (Direct Office Expense)"])
        self.cb_desc = QLineEdit()
        self.cb_desc.setPlaceholderText("Description (e.g., Running Bill #1 Cheque Deposited)")
        self.cb_amt = QDoubleSpinBox()
        self.cb_amt.setRange(0.01, 500_000_000)
        self.cb_amt.setPrefix("NPR ")
        save_cb_btn = QPushButton("Save Entry")
        save_cb_btn.clicked.connect(self.add_cash_bank_entry)
        for w in [self.cb_date, self.cb_account, self.cb_flow, self.cb_desc, self.cb_amt, save_cb_btn]:
            ef.addWidget(w)

        top_row.addWidget(acc_box, 2)
        top_row.addWidget(entry_box, 3)
        layout.addLayout(top_row)

        self.accounts_balance_table = QTableWidget(0, 5)
        self.accounts_balance_table.setHorizontalHeaderLabels(
            ["Account Name", "Type", "Opening Balance", "Total In (+)", "Current Available Balance"]
        )
        self.accounts_balance_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.accounts_balance_table.setMaximumHeight(165)
        layout.addWidget(self.accounts_balance_table)

        self.cash_book_table = QTableWidget(0, 6)
        self.cash_book_table.setHorizontalHeaderLabels(
            ["BS Date", "Account", "Category", "Description", "Money In (+)", "Money Out (-)"]
        )
        self.cash_book_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.cash_book_table)
        return widget

    def add_account(self):
        name = self.acc_name.text().strip()
        if not name:
            return
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO accounts (name, account_type, opening_balance) VALUES (?, ?, ?)",
                (name, self.acc_type.currentText(), self.acc_open.value()),
            )
        self.acc_name.clear()
        self.acc_open.setValue(0)
        self.refresh_all()

    def add_cash_bank_entry(self):
        if self.cb_account.count() == 0 or self.cb_amt.value() <= 0:
            return
        flow = "IN" if self.cb_flow.currentIndex() == 0 else "OUT"
        desc = self.cb_desc.text().strip() or "Cash/Bank Entry"
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO cash_bank_txns (bs_date, account_id, flow_type, category, description, amount)
                VALUES (?, ?, ?, 'Direct Entry', ?, ?)
                """,
                (self.cb_date.text().strip(), self.cb_account.currentData(), flow, desc, self.cb_amt.value()),
            )
        self.cb_desc.clear()
        self.cb_amt.setValue(0)
        self.refresh_all()

    # ==================================================================
    # TAB 4: SITE SUPERVISOR PETTY CASH & DAILY LABOR KHARCHA
    # ==================================================================
    def _build_site_petty_cash_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        top = QHBoxLayout()
        sup_box = QGroupBox("Add Site Supervisor / In-Charge")
        sf = QHBoxLayout(sup_box)
        self.sup_name = QLineEdit()
        self.sup_name.setPlaceholderText("Supervisor Name (e.g., Ram Bahadur)")
        self.sup_site = QLineEdit()
        self.sup_site.setPlaceholderText("Site Name")
        add_sup_btn = QPushButton("Add Supervisor")
        add_sup_btn.clicked.connect(self.add_supervisor)
        for w in [self.sup_name, self.sup_site, add_sup_btn]:
            sf.addWidget(w)

        pc_box = QGroupBox("Record Advance Given to Supervisor OR Site Kharcha Spent")
        pf = QHBoxLayout(pc_box)
        self.pc_date = QLineEdit(today_bs())
        self.pc_date.setMaximumWidth(100)
        self.pc_sup = QComboBox()
        self.pc_type = QComboBox()
        self.pc_type.addItems(
            [
                "ADVANCE_GIVEN (Office Gives Cash to Supervisor)",
                "EXPENSE_SPENT (Supervisor Spent on Sand/Labor/Tea)",
                "CASH_RETURNED (Supervisor Returns Unused Cash)",
            ]
        )
        self.pc_account = QComboBox()
        self.pc_desc = QLineEdit()
        self.pc_desc.setPlaceholderText("e.g., Sand unloading + 4 daily helpers")
        self.pc_amt = QDoubleSpinBox()
        self.pc_amt.setRange(0.01, 50_000_000)
        self.pc_amt.setPrefix("NPR ")
        save_pc_btn = QPushButton("Save Entry")
        save_pc_btn.clicked.connect(self.add_petty_cash_entry)
        for w in [self.pc_date, self.pc_sup, self.pc_type, self.pc_account, self.pc_desc, self.pc_amt, save_pc_btn]:
            pf.addWidget(w)

        top.addWidget(sup_box, 2)
        top.addWidget(pc_box, 4)
        layout.addLayout(top)

        self.sup_summary_table = QTableWidget(0, 6)
        self.sup_summary_table.setHorizontalHeaderLabels(
            ["Supervisor Name", "Assigned Site", "Total Advance Given", "Total Site Kharcha Spent", "Cash Returned", "Cash Still With Supervisor"]
        )
        self.sup_summary_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.sup_summary_table.setMaximumHeight(175)
        layout.addWidget(self.sup_summary_table)

        self.pc_log_table = QTableWidget(0, 5)
        self.pc_log_table.setHorizontalHeaderLabels(["BS Date", "Supervisor", "Type", "Description", "Amount (NPR)"])
        self.pc_log_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.pc_log_table)
        return widget

    def add_supervisor(self):
        name = self.sup_name.text().strip()
        if not name:
            return
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO site_supervisors (name, site_name) VALUES (?, ?)",
                (name, self.sup_site.text().strip()),
            )
        self.sup_name.clear()
        self.sup_site.clear()
        self.refresh_all()

    def add_petty_cash_entry(self):
        if self.pc_sup.count() == 0 or self.pc_amt.value() <= 0:
            return
        idx = self.pc_type.currentIndex()
        etype = ["ADVANCE_GIVEN", "EXPENSE_SPENT", "CASH_RETURNED"][idx]
        amt = self.pc_amt.value()
        bs_dt = self.pc_date.text().strip()
        sup_id = self.pc_sup.currentData()
        sup_name = self.pc_sup.currentText()
        acc_id = self.pc_account.currentData()
        desc = self.pc_desc.text().strip() or etype

        with get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO site_petty_cash (bs_date, supervisor_id, entry_type, account_id, description, amount) VALUES (?, ?, ?, ?, ?, ?)",
                (bs_dt, sup_id, etype, acc_id, desc, amt),
            )
            if acc_id and etype in ("ADVANCE_GIVEN", "CASH_RETURNED"):
                flow = "OUT" if etype == "ADVANCE_GIVEN" else "IN"
                conn.execute(
                    """
                    INSERT INTO cash_bank_txns (bs_date, account_id, flow_type, category, reference_id, description, amount)
                    VALUES (?, ?, ?, 'Site Petty Cash', ?, ?, ?)
                    """,
                    (bs_dt, acc_id, flow, cur.lastrowid, f"{etype}: {sup_name} ({desc})", amt),
                )
        self.pc_desc.clear()
        self.pc_amt.setValue(0)
        self.refresh_all()

    # ==================================================================
    # TAB 5: MISTRI / SUBCONTRACTOR MEASUREMENT & ADVANCE LEDGER
    # ==================================================================
    def _build_mistri_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        box = QGroupBox("Record Mistri / Subcontractor Work Measurement OR Weekly Cash Advance")
        row = QHBoxLayout(box)

        self.mst_date = QLineEdit(today_bs())
        self.mst_date.setMaximumWidth(100)
        self.mst_party = QComboBox()
        self.mst_type = QComboBox()
        self.mst_type.addItems(["WORK_MEASURED (Adds Payable to Mistri)", "ADVANCE_PAID (Reduces Payable to Mistri)"])
        self.mst_site = QLineEdit()
        self.mst_site.setPlaceholderText("Site Name")
        self.mst_desc = QLineEdit()
        self.mst_desc.setPlaceholderText("e.g., Brick Masonry / Plastering")
        self.mst_qty = QDoubleSpinBox()
        self.mst_qty.setRange(0, 1_000_000)
        self.mst_qty.setPrefix("Qty ")
        self.mst_unit = QLineEdit("Sq.Ft")
        self.mst_unit.setMaximumWidth(65)
        self.mst_rate = QDoubleSpinBox()
        self.mst_rate.setRange(0, 1_000_000)
        self.mst_rate.setPrefix("Rate/Amt ")
        self.mst_account = QComboBox()

        save_mst_btn = QPushButton("Save Mistri Entry")
        save_mst_btn.clicked.connect(self.add_mistri_entry)

        for w in [
            self.mst_date,
            self.mst_party,
            self.mst_type,
            self.mst_site,
            self.mst_desc,
            self.mst_qty,
            self.mst_unit,
            self.mst_rate,
            self.mst_account,
            save_mst_btn,
        ]:
            row.addWidget(w)

        layout.addWidget(box)

        self.mistri_table = QTableWidget(0, 8)
        self.mistri_table.setHorizontalHeaderLabels(
            ["BS Date", "Mistri / Contractor", "Type", "Site", "Work / Note", "Qty & Unit", "Rate", "Total Amount (NPR)"]
        )
        self.mistri_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.mistri_table)
        return widget

    def add_mistri_entry(self):
        if self.mst_party.count() == 0:
            return
        is_work = self.mst_type.currentIndex() == 0
        etype = "WORK_MEASURED" if is_work else "ADVANCE_PAID"
        qty = self.mst_qty.value()
        rate = self.mst_rate.value()
        total_amt = round(qty * rate, 2) if (is_work and qty > 0) else round(rate, 2)
        if total_amt <= 0:
            QMessageBox.warning(self, "Invalid Amount", "Enter valid Qty*Rate or Advance Amount.")
            return

        bs_dt = self.mst_date.text().strip()
        party_id = self.mst_party.currentData()
        party_name = self.mst_party.currentText()
        acc_id = self.mst_account.currentData()
        desc = self.mst_desc.text().strip() or etype

        with get_connection() as conn:
            cur = conn.execute(
                """
                INSERT INTO mistri_entries (bs_date, party_id, entry_type, site_name, work_description, qty, unit, rate, amount, account_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (bs_dt, party_id, etype, self.mst_site.text().strip(), desc, qty, self.mst_unit.text().strip(), rate, total_amt, acc_id),
            )
            if not is_work and acc_id:
                conn.execute(
                    """
                    INSERT INTO cash_bank_txns (bs_date, account_id, flow_type, category, reference_id, description, amount)
                    VALUES (?, ?, 'OUT', 'Mistri Advance', ?, ?, ?)
                    """,
                    (bs_dt, acc_id, cur.lastrowid, f"Mistri Advance: {party_name} ({desc})", total_amt),
                )
        self.mst_desc.clear()
        self.mst_rate.setValue(0)
        self.refresh_all()

    # ==================================================================
    # TAB 6: AUDIT LOG
    # ==================================================================
    def _build_audit_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        self.audit_table = QTableWidget(0, 5)
        self.audit_table.setHorizontalHeaderLabels(["Timestamp", "Action", "Module", "Record ID", "Details"])
        self.audit_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.audit_table)
        return widget

    # ==================================================================
    # MASTER REFRESH
    # ==================================================================
    def refresh_all(self):
        cur_party_sel = self.ledger_party_combo.currentData()
        with get_connection() as conn:
            parties = conn.execute("SELECT * FROM parties ORDER BY name ASC").fetchall()
            accounts = conn.execute("SELECT * FROM accounts ORDER BY id ASC").fetchall()
            supervisors = conn.execute("SELECT * FROM site_supervisors ORDER BY name ASC").fetchall()

            # Sync Combos
            for combo in [self.pur_party, self.pay_party, self.mst_party]:
                combo.clear()
                for p in parties:
                    combo.addItem(p["name"], p["id"])

            self.ledger_party_combo.blockSignals(True)
            self.ledger_party_combo.clear()
            for p in parties:
                self.ledger_party_combo.addItem(p["name"], p["id"])
            if cur_party_sel:
                idx = self.ledger_party_combo.findData(cur_party_sel)
                if idx >= 0:
                    self.ledger_party_combo.setCurrentIndex(idx)
            self.ledger_party_combo.blockSignals(False)

            for acc_combo in [self.pur_account, self.pay_account, self.cb_account, self.pc_account, self.mst_account]:
                acc_combo.clear()
                for a in accounts:
                    acc_combo.addItem(f"{a['name']} ({a['account_type']})", a["id"])
                idx = acc_combo.findText("Agricultural Development Bank Limited", Qt.MatchContains)
                if idx >= 0:
                    acc_combo.setCurrentIndex(idx)

            self.pc_sup.clear()
            for s in supervisors:
                self.pc_sup.addItem(f"{s['name']} ({s['site_name'] or 'Site'})", s["id"])

            # Refresh Bills Table (Tab 1)
            bills = conn.execute(
                """
                SELECT pb.*, p.name AS party_name,
                       COALESCE((SELECT SUM(allocated_amount) FROM payment_allocations WHERE bill_id = pb.id), 0) AS paid_amt
                FROM purchase_bills pb
                JOIN parties p ON p.id = pb.party_id
                ORDER BY pb.id DESC
                """
            ).fetchall()
            self.bills_table.setRowCount(0)
            for b in bills:
                it_rows = conn.execute(
                    "SELECT item_name, qty, unit FROM purchase_items WHERE bill_id = ?", (b["id"],)
                ).fetchall()
                summary = ", ".join([f"{i['item_name']} ({i['qty']}{i['unit']})" for i in it_rows])
                due = round(float(b["total_amount"]) - float(b["paid_amt"]), 2)
                n_img = conn.execute(
                    "SELECT COUNT(*) FROM attachments WHERE owner_type = 'BILL' AND owner_id = ?", (b["id"],)
                ).fetchone()[0]
                vals = [
                    str(b["id"]),
                    b["bs_date"],
                    b["party_name"],
                    b["bill_no"] or "-",
                    summary,
                    f"{b['total_amount']:,.2f}",
                    f"{b['paid_amt']:,.2f}",
                    f"{due:,.2f}",
                    f"📎 {n_img}" if n_img else "-",
                ]
                r = self.bills_table.rowCount()
                self.bills_table.insertRow(r)
                for c, val in enumerate(vals):
                    cell = QTableWidgetItem(val)
                    if c == 7:
                        f = QFont()
                        f.setBold(True)
                        cell.setFont(f)
                        cell.setForeground(QColor("#FF6B6B" if due > 0 else "#51CF66"))
                    self.bills_table.setItem(r, c, cell)

            # Refresh Parties Summary Table (Tab 2)
            self.parties_summary_table.setRowCount(0)
            only_due = self.only_due_chk.isChecked()
            for p in parties:
                _, _, tot_dr, tot_cr, bal = self._compute_party_statement(p["id"])
                if only_due and bal <= 0:
                    continue
                status = (
                    f"Left to Pay: {bal:,.2f}"
                    if bal > 0
                    else (f"Left to Receive: {abs(bal):,.2f}" if bal < 0 else "Settled (0.00)")
                )
                vals = [p["name"], p["party_type"], f"{tot_dr:,.2f}", f"{tot_cr:,.2f}", f"{abs(bal):,.2f}", status]
                r = self.parties_summary_table.rowCount()
                self.parties_summary_table.insertRow(r)
                for c, val in enumerate(vals):
                    cell = QTableWidgetItem(val)
                    if c == 5:
                        f = QFont()
                        f.setBold(True)
                        cell.setFont(f)
                        cell.setForeground(QColor("#FF6B6B" if bal > 0 else "#51CF66"))
                    self.parties_summary_table.setItem(r, c, cell)

            # Refresh Cash & Bank Balances (Tab 3)
            self.accounts_balance_table.setRowCount(0)
            for a in accounts:
                flows = conn.execute(
                    """
                    SELECT
                        COALESCE(SUM(CASE WHEN flow_type = 'IN' THEN amount ELSE 0 END), 0) AS tot_in,
                        COALESCE(SUM(CASE WHEN flow_type = 'OUT' THEN amount ELSE 0 END), 0) AS tot_out
                    FROM cash_bank_txns WHERE account_id = ?
                    """,
                    (a["id"],),
                ).fetchone()
                avail = round(float(a["opening_balance"]) + float(flows["tot_in"]) - float(flows["tot_out"]), 2)
                vals = [
                    a["name"],
                    a["account_type"],
                    f"{a['opening_balance']:,.2f}",
                    f"{flows['tot_in']:,.2f}",
                    f"{avail:,.2f}",
                ]
                r = self.accounts_balance_table.rowCount()
                self.accounts_balance_table.insertRow(r)
                for c, val in enumerate(vals):
                    self.accounts_balance_table.setItem(r, c, QTableWidgetItem(val))

            cb_rows = conn.execute(
                """
                SELECT c.*, a.name AS acc_name FROM cash_bank_txns c
                JOIN accounts a ON a.id = c.account_id ORDER BY c.id DESC LIMIT 200
                """
            ).fetchall()
            self.cash_book_table.setRowCount(0)
            for cb in cb_rows:
                vals = [
                    cb["bs_date"],
                    cb["acc_name"],
                    cb["category"],
                    cb["description"],
                    f"{cb['amount']:,.2f}" if cb["flow_type"] == "IN" else "-",
                    f"{cb['amount']:,.2f}" if cb["flow_type"] == "OUT" else "-",
                ]
                r = self.cash_book_table.rowCount()
                self.cash_book_table.insertRow(r)
                for c, val in enumerate(vals):
                    self.cash_book_table.setItem(r, c, QTableWidgetItem(val))

            # Refresh Site Supervisor Petty Cash (Tab 4)
            self.sup_summary_table.setRowCount(0)
            for s in supervisors:
                sums = conn.execute(
                    """
                    SELECT
                        COALESCE(SUM(CASE WHEN entry_type = 'ADVANCE_GIVEN' THEN amount ELSE 0 END), 0) AS adv,
                        COALESCE(SUM(CASE WHEN entry_type = 'EXPENSE_SPENT' THEN amount ELSE 0 END), 0) AS exp,
                        COALESCE(SUM(CASE WHEN entry_type = 'CASH_RETURNED' THEN amount ELSE 0 END), 0) AS ret
                    FROM site_petty_cash WHERE supervisor_id = ?
                    """,
                    (s["id"],),
                ).fetchone()
                in_hand = round(float(sums["adv"]) - float(sums["exp"]) - float(sums["ret"]), 2)
                vals = [
                    s["name"],
                    s["site_name"] or "-",
                    f"{sums['adv']:,.2f}",
                    f"{sums['exp']:,.2f}",
                    f"{sums['ret']:,.2f}",
                    f"{in_hand:,.2f}",
                ]
                r = self.sup_summary_table.rowCount()
                self.sup_summary_table.insertRow(r)
                for c, val in enumerate(vals):
                    self.sup_summary_table.setItem(r, c, QTableWidgetItem(val))

            pc_logs = conn.execute(
                """
                SELECT pc.*, s.name AS sup_name FROM site_petty_cash pc
                JOIN site_supervisors s ON s.id = pc.supervisor_id ORDER BY pc.id DESC LIMIT 200
                """
            ).fetchall()
            self.pc_log_table.setRowCount(0)
            for pl in pc_logs:
                vals = [pl["bs_date"], pl["sup_name"], pl["entry_type"], pl["description"], f"{pl['amount']:,.2f}"]
                r = self.pc_log_table.rowCount()
                self.pc_log_table.insertRow(r)
                for c, val in enumerate(vals):
                    self.pc_log_table.setItem(r, c, QTableWidgetItem(val))

            # Refresh Mistri Table (Tab 5)
            mst_rows = conn.execute(
                """
                SELECT m.*, p.name AS party_name FROM mistri_entries m
                JOIN parties p ON p.id = m.party_id ORDER BY m.id DESC LIMIT 200
                """
            ).fetchall()
            self.mistri_table.setRowCount(0)
            for m in mst_rows:
                vals = [
                    m["bs_date"],
                    m["party_name"],
                    m["entry_type"],
                    m["site_name"] or "-",
                    m["work_description"],
                    f"{m['qty']} {m['unit'] or ''}" if m["entry_type"] == "WORK_MEASURED" else "-",
                    f"{m['rate']:,.2f}" if m["entry_type"] == "WORK_MEASURED" else "-",
                    f"{m['amount']:,.2f}",
                ]
                r = self.mistri_table.rowCount()
                self.mistri_table.insertRow(r)
                for c, val in enumerate(vals):
                    self.mistri_table.setItem(r, c, QTableWidgetItem(val))

            # Refresh Audit Log (Tab 6)
            audits = conn.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT 300").fetchall()
            self.audit_table.setRowCount(0)
            for au in audits:
                vals = [au["timestamp"], au["action"], au["table_name"], str(au["record_id"] or "-"), au["details"]]
                r = self.audit_table.rowCount()
                self.audit_table.insertRow(r)
                for c, val in enumerate(vals):
                    self.audit_table.setItem(r, c, QTableWidgetItem(val))

        self._refresh_unpaid_bills_combo()
        self.refresh_party_statement()


if __name__ == "__main__":
    init_db()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = ConstructionLedgerProApp()
    window.show()
    sys.exit(app.exec())