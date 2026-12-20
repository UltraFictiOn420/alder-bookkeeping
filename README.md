# Alder Bookkeeping

**Windows x64 · 0.3.3 · 20 December 2026 · Evaluation release**

Alder keeps your books on a local drive. Practise a month-end close, trace a payment from an invoice to a bank statement, or review an employee's pay history. The portable edition includes Python and starts in your usual browser. You can use it offline.

[**Get the Windows ZIP**](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/download/v0.3.3/Alder-Bookkeeping-0.3.3-Portable-Windows-x64.zip) · [All release files](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/tag/v0.3.3) · [First use and upgrades](packaging/Start-Here.txt) · [What's changed](App/CHANGELOG.md)

> [!IMPORTANT]
> Use fictional information only. The launcher is unsigned. Ledgers, attachments and backups are unencrypted. One backup includes **every company** in the file. Payroll and cheque printing are for evaluation. See [scope and limits](App/PAYROLL.md).

## Start with a practice company

1. Sign in to GitHub with access to this repository. Under **Assets**, choose **Alder-Bookkeeping-0.3.3-Portable-Windows-x64.zip**. The separate source archives are for development.
2. Extract the **whole ZIP** into a new, writable folder on a trusted PC or USB drive. Open **Alder Portable** and double-click **Alder Books.exe**. Keep the small launcher window open.
3. Create a local login. Choose **Practice** and try **Heating & plumbing**. At Copper Finch Mechanical, trace a copied expense, enter a late transfer and service charge, then reconcile the bank and explain the balances.
4. Use **Ctrl+K** to find records, tools and help. Press **F1** for guidance inside a form. The searchable [offline handbook](docs/Alder-Bookkeeping-Guide-0.3.3.html) is included in the ZIP.
5. Use **Save copy** for a separate backup. Sign out, close the browser tab and choose **Back up & exit**. Wait for the launcher to close, then use Windows to safely eject the drive.

**Upgrading from 0.3.2 or earlier?** Preserve the old folder. Before the first launch, follow the [copy and upgrade instructions](packaging/Start-Here.txt). Alder 0.3.3 upgrades a *copy* of the ledger to format 2 and saves a checkpoint. Earlier programs cannot open format 2. [Recovery instructions](packaging/Recovery.txt)

![The practice centre at Copper Finch Mechanical in Edmonton, showing five month-end tasks for a fictional plumbing business](docs/alberta.png)

## Try six new Alberta cases

The 15 practice scenarios include six new Alberta businesses with 30 fictional employees. Each Alberta case has six months of sales, purchases, shifts, pay, assets, inventory and banking, five month-end checks and a question based on its own history.

| Community | Business | Try finding |
|---|---|---|
| Edmonton | Copper Finch Mechanical | Dylan's hourly raise |
| Calgary | Oat & Ember Bakehouse | The value of remaining flour |
| Lethbridge | Coulee Bench Ag Repair | The service trailer's book value |
| Red Deer | Juniper Bend Grounds | Revenue in its busiest month |
| Grande Prairie | Boreal Spur Freight | Joanne's first gross pay |
| Canmore | Pika Ridge Guesthouse | Ivy's remaining vacation hours |

## What's in the books

- **Sales and purchases** — quotes, orders, invoices, bills, expenses, payments, contact terms and private drafts.
- **Banking** — statement imports, grouped deposits and fees, cheque references, outstanding items and bank-to-books reports.
- **Employees and payroll** — dated rates, hours, leave, payroll previews, pay statements and optional Canadian deduction reference checks. [Supported cases](App/PAYROLL.md)
- **Accounting and review** — journal entries, scheduled work, depreciation, period locks, year-end checks and review of changed records before approval.
- **Reporting** — dated reports, CSV and workbook exports, search and comparison of two copies of a company's history.

## Development and verification

The application source lives in [App](App). For a development run, use Python 3.12 from the repository root. This command creates a separate local evaluation file.

~~~sh
python -B App/run.py --db scratch/practice.sqlite3 --port 0 --open --daily
~~~

[Build and test instructions](docs/TESTING.md) · [Release checksums](SHA256SUMS.txt) · [Review roadmap](docs/ROADMAP.md) · [Six source snapshots](docs/HISTORY.md) · [Reporting a concern](SECURITY.md) · [Contributing](App/CONTRIBUTING.md)

Alder is licensed under [AGPL-3.0-or-later](LICENSE). See the [full licence](COPYING), [icon attribution](App/licenses/Lucide.txt) and [runtime notices](packaging/notices).
