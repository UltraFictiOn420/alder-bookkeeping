# Alder Bookkeeping

**Windows x64 · 0.4.1 · 20 December 2026 · Evaluation build**

Alder keeps your books on a local drive. Practise a month-end close, trace a payment from an invoice to a bank statement, or review an employee's pay history. The portable edition includes Python and starts in your usual browser. You can use it offline.

[Practice guide and company list](docs/PRACTICE.md) · [Accounting fixes and open work](docs/RELEASE-CHECKLIST.md) · [First use and upgrades](packaging/Start-Here.txt) · [What's changed](App/CHANGELOG.md) · [Previous 0.3.3 release](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/tag/v0.3.3)

> [!IMPORTANT]
> Use fictional information only. The launcher is unsigned. Ledgers, attachments and backups are unencrypted. One backup includes **every company** in the file. Payroll and cheque printing are for evaluation. See [scope and limits](App/PAYROLL.md).

## Start with a practice company

1. Use **Alder-Bookkeeping-0.4.1-Portable-Windows-x64.zip** supplied with this update, or [build the portable edition from this source](docs/TESTING.md). GitHub's source archives omit the runtime and launcher binaries.
2. Extract the **whole ZIP** into a new, writable folder on a trusted PC or USB drive. Open **Alder Portable** and double-click **Alder Books.exe**. Keep the small launcher window open.
3. Create a local login. Choose **Practice** and select a business. On **Overview**, choose **Run payroll** to review the five employees, hours and deductions. After posting, open a pay stub, review the next shift and choose **Prepare next payday**.
4. Use **Ctrl+K** to find records, tools and help. Press **F1** for guidance inside a form. The searchable [offline handbook](docs/Alder-Bookkeeping-Guide-0.4.1.html) is included in the ZIP.
5. Use **Save copy** for a separate backup. Sign out, close the browser tab and choose **Back up & exit**. Wait for the launcher to close, then use Windows to safely eject the drive.

**Keeping older books?** In the old launcher, choose **Save copy**, then **Back up & exit**. Preserve the original folder. Follow [Start Here](packaging/Start-Here.txt) before starting the new version. Versions 0.4.0 and 0.4.1 share ledger format 3. A copy from 0.3.3 or earlier needs a format upgrade. [Recovery instructions](packaging/Recovery.txt)

**Using an earlier practice company?** Choose **Open a stocked copy**, then **Start practice**. This creates a separate book. Your earlier entries and lessons remain in the original. **Reset practice** archives a book.

## What's ready on day one

Each of the 15 businesses starts with six months of records, 12 posted payrolls, 52 pay statements, 10 customers, 8 suppliers, 42 invoices, 29 bills and 23 supporting PDFs. Explore 20 tasks and 14 editable examples in the [Practice centre](docs/PRACTICE.md). Record a customer payment, turn a quote into an invoice or resolve the previous month's bank discrepancy.

![Five employees at Juniper Design Co. with hours, deductions and take-home pay for the first half of December](docs/practice-payroll.png)

## A receipt for an already paid bill

Enter an expense with the supplier and reference of a paid bill. Alder compares bills and expenses even if the spacing or punctuation changed. Check the date, amount and supplier, then choose **Attach receipt instead** to keep the evidence with that bill. The bank balance stays unchanged. A genuine separate purchase requires a reason. Existing duplicates still need individual review.

Six accounting scenarios passed, including competing month-end changes and conflicting cheque numbers. See the [test record](docs/TESTING.md) and [remaining 1.0 requirements](docs/RELEASE-CHECKLIST.md).

## Try an Alberta company

Seven companies span six Alberta communities. A new copy starts with an open pay period and five unfinished month-end checks. Each has a question you can answer from the records.

| Community | Business | Try finding |
|---|---|---|
| Edmonton | Juniper Design Co. | Jamie's first gross pay after a raise |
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

[Build and test instructions](docs/TESTING.md) · [Release checksums](SHA256SUMS.txt) · [1.0 checklist](docs/RELEASE-CHECKLIST.md) · [Source history](docs/HISTORY.md) · [Reporting a concern](SECURITY.md) · [Contributing](App/CONTRIBUTING.md)

Alder is licensed under [AGPL-3.0-or-later](LICENSE). See the [full licence](COPYING), [icon attribution](App/licenses/Lucide.txt) and [runtime notices](packaging/notices).
