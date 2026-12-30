# ConstructionLedgerPro

ConstructionLedgerPro is an internal desktop ERP for construction-office financial records, Nepali Bikram Sambat dates, employee and labor ledgers, and document attachments.

## Features

- Purchase bills and bill-by-bill supplier payments
- Party ledgers, reconciliation statements, and item-rate search
- Cash and bank ledgers
- Staff and site petty-cash management
- Employee salary, advance, deduction, and payment records
- Mistri/labor measurement and advance ledgers
- Audit history and database backup
- Image and PDF attachments
- Excel and A4 PDF exports

## Requirements

- Python 3.10 or newer
- PySide6
- nepali-datetime
- openpyxl
- reportlab

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

Windows PowerShell activation:

```powershell
.venv\Scripts\Activate.ps1
```

## Packaged application

A packaged Windows executable is included at:

```text
dist/ConstructionLedgerPro.exe
```

## Data storage

SQLite data and attachments are created next to the source script or packaged executable:

```text
construction_ledger_pro.db
attachments/
```

Back up the database and the complete `attachments` directory together. Use the application backup action before changing or replacing database files.
