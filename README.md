# Alder Bookkeeping 0.5.0

**First regular release · Windows x64 · For evaluation with fictional records**

Alder runs offline from a writable folder on a Windows PC or USB drive. The portable ZIP includes the launcher, Python runtime and searchable handbook. No installation is required.

**[Download Alder for Windows x64](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/download/v0.5.0/Alder-Bookkeeping-0.5.0-Portable-Windows-x64.zip)** · [All release files](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/tag/v0.5.0) · [Offline handbook](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/download/v0.5.0/Alder-Bookkeeping-Guide-0.5.0.html) · [Checksums](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/download/v0.5.0/SHA256SUMS.txt)

Sign in with a GitHub account that has access to this private repository. Choose **Alder-Bookkeeping-0.5.0-Portable-Windows-x64.zip** under **Assets**. GitHub’s source archives omit the launcher and runtime.

> [!IMPORTANT]
> Use fictional records only. The Windows launcher is unsigned. Books, documents, backups and exports are unencrypted. One backup contains all the companies in that database. Payroll, cheque printing and the experimental Sage reader still require independent validation. [Scope and limits](SECURITY.md)

## Start with a practice company

1. Extract the **whole ZIP** into a new, writable folder on a trusted PC or USB drive. Open **Alder Portable** and double-click **Alder Books.exe**. Keep the small launcher window open.
2. Create a local login. Choose **Practice** and select a business. On **Overview**, choose **Run payroll** to review the five employees, hours and deductions. After posting, open a pay stub, review the next shift and choose **Prepare next payday**.
3. Use **Ctrl+K** to find records, tools and help. Press **F1** for guidance inside a form.
4. Use **Save copy** for a separate backup. Sign out, close the browser tab and choose **Back up & exit**. Wait for the launcher to close before ejecting the drive.

**Coming from an earlier version?** In the old launcher, choose **Save copy**, then **Back up & exit**. Keep the original folder intact. Follow [Start Here](packaging/Start-Here.txt) to open a verified copy in a fresh folder. Alder 0.5.0 converts earlier ledgers to format 4. Older versions cannot reopen a converted book. [Recovery instructions](packaging/Recovery.txt)

**Using an earlier practice company?** Choose **Open a stocked copy**, then **Start practice**. Your earlier entries and lessons remain in the original. **Reset practice** archives a book.

## Try a Sage 50 Canada transfer

1. Choose **Import from Sage 50** on the welcome screen or in the business switcher. Select **Try sample transfer** for Willow Rim Cycles in Edmonton.
2. Check the mappings and outstanding items. The sample trial balance should show **$9,070** on each side.
3. Confirm to open a separate business. Inspect **Transfer record** on Overview, search for **winter overhaul** and save a report.

The wizard uses supported exports and opening schedules. Earlier payroll and journals are reference history. Review payroll setup separately. [Transfer instructions and limits](docs/TRANSFER.md) · [Release notes](docs/RELEASE-0.5.0.md)

## Opening a larger company

For 20,000 ledger lines or more, Quick view displays bank balances, profit for the period, debit and credit totals and 100 ledger or audit records per page. Search by memo, journal or account, change the sort direction, or revise the dates and refresh. The audit trail includes all dates. **Open full workspace** loads all details for posting, printing and complete exports.

## What's ready on day one

Each of the 15 businesses starts with six months of records, 12 posted payrolls, 52 pay statements, 10 customers, 8 suppliers, 42 invoices, 29 bills and 23 supporting PDFs. Explore 21 tasks and 14 editable examples in the [Practice centre](docs/PRACTICE.md). Record a customer payment, turn a quote into an invoice or resolve the previous month's bank discrepancy.

![Five employees at Juniper Design Co. with hours, deductions and take-home pay for the first half of December](docs/practice-payroll.png)

## A receipt for an already paid bill

Enter an expense with the supplier and reference of a paid bill. Alder compares bills and expenses even if the spacing or punctuation changed. Check the date, amount and supplier, then choose **Attach receipt instead** to keep the evidence with that bill. The bank balance stays unchanged. A genuine separate purchase requires a reason. Existing duplicates still need individual review.

See the [Windows test results](docs/TESTING.md) and [remaining checks](docs/RELEASE-CHECKLIST.md).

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

[Build and test instructions](docs/TESTING.md) · [Archive checksums](SHA256SUMS.txt) · [1.0 checklist](docs/RELEASE-CHECKLIST.md) · [Source history](docs/HISTORY.md) · [Reporting a concern](SECURITY.md) · [Contributing](App/CONTRIBUTING.md)

Alder is licensed under [AGPL-3.0-or-later](LICENSE). See the [full licence](COPYING), [icon attribution](App/licenses/Lucide.txt) and [runtime notices](packaging/notices).
