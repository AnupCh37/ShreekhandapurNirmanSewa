# Shreekhandapur Nirman Sewa

[![Website](https://img.shields.io/badge/Website-Next.js-142638?style=for-the-badge&logo=nextdotjs&logoColor=white)](./construction-website)
[![Desktop ERP](https://img.shields.io/badge/Desktop-ERP-41cd52?style=for-the-badge&logo=qt&logoColor=white)](./construction-office-erp)
[![Status](https://img.shields.io/badge/Status-Active-d6a64b?style=for-the-badge)](.)

A construction company repository for **Shreekhandapur Nirman Sewa**, containing a public project website and an internal construction-office ledger application.

## Applications

| Application | Purpose | Stack |
|---|---|---|
| [`construction-website`](./construction-website) | Company profile, services, project portfolio, and contact information | Next.js 16, React 19, Tailwind CSS |
| [`construction-office-erp`](./construction-office-erp) | Internal accounting, ledgers, payroll, petty cash, labor records, attachments, and exports | Python, PySide6, SQLite |

## Website

The responsive Next.js website includes:

- Company overview and leadership profiles
- Residential, commercial, renovation, turnkey, and specialized construction services
- Portfolio projects across Nepal with an interactive Leaflet map
- Project contact details and an inquiry form
- Responsive desktop and mobile navigation

### Run locally

```bash
cd construction-website
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).
Actual Website: shreekhandapurnirmansewa.com.np

### Website commands

| Command | Description |
|---|---|
| `npm run dev` | Start the development server |
| `npm run build` | Create a production build |
| `npm run start` | Start the production server |
| `npm run lint` | Run ESLint |

The contact form currently provides an in-browser confirmation. To receive submissions by email or store them in a database, connect `app/contact/page.js` to an API route or third-party form service.

## Desktop ERP

**ConstructionLedgerPro** is an internal desktop application for Nepali construction offices. It uses a local SQLite database and supports the following records and workflows:

- Purchase bills and bill-by-bill supplier payments
- Party ledgers and item-rate history
- Cash and bank book entries
- Employee, staff, and site petty-cash records
- Salary and employee payment tracking
- Mistri and labor measurement ledgers
- Bill, receipt, statement, and PDF/image attachments
- Audit logs and database backups
- Excel and printable A4 PDF exports
- Bikram Sambat (BS) dates

### Run from source

Use Python 3.10 or newer.

```bash
cd construction-office-erp
python -m venv .venv
```

Activate the environment:

- macOS/Linux:

  ```bash
  source .venv/bin/activate
  ```

- Windows:

  ```powershell
  .venv\Scripts\Activate.ps1
  ```

Install dependencies and launch:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

The packaged Windows executable is available at [`construction-office-erp/dist/ConstructionLedgerPro.exe`](./construction-office-erp/dist/ConstructionLedgerPro.exe).

### Data storage

The application stores SQLite data and attachments beside the executable or source entry point:

- `construction_ledger_pro.db`
- `attachments/`

Back up both locations together. Use the application's daily backup action before moving or replacing database files.

## Repository structure

```text
.
├── construction-website/
│   ├── app/                 # Next.js routes and pages
│   ├── components/          # Shared website components
│   └── public/images/       # Logos, services, team, and portfolio assets
├── construction-office-erp/
│   ├── main.py              # PySide6 desktop application
│   ├── database.py          # SQLite schema and database helpers
│   ├── requirements.txt     # Python dependencies
│   └── dist/                # Packaged Windows application
└── README.md
```

## Contact

- Email: [shreekhandapurnirmansewa@gmail.com](mailto:shreekhandapurnirmansewa@gmail.com)
- Phone: [+977 985-1094124](tel:+9779851094124)
- Location: Kavrepalanchowk, Nepal
