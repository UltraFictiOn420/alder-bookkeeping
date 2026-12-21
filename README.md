# Alder Bookkeeping 0.5.0

**Windows x64 · Fictional data only · Development candidate**

**[Download Alder-Bookkeeping-0.5.0-Portable-Windows-x64.zip](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50714959851/artifacts/17402670600)** · [File checksum](docs/0.5.0.sha256) · [Windows checks](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50714959851)

Sign in with a GitHub account that can read this private project. Save and extract the whole ZIP. The workflow retains this download for 90 days subject to repository settings. A separate [source snapshot](https://github.com/UltraFictiOn420/alder-bookkeeping/tree/b2854d4c3b1e0ca98b91805a2b0d2ef628f67ddb) remains available for rebuilding.

Use the [Sage 50 Canada guide](docs/TRANSFER.md) and the [retest matrix](docs/RELEASE-CHECKLIST.md). See [build and test instructions](docs/TESTING.md). The source archive excludes Windows binaries and the bundled Python runtime.

1. Choose **Import from Sage 50** on the welcome screen or in the business switcher.
2. Try the fictional Willow Rim Cycles transfer first. Check the accounts, amounts and outstanding items.
3. Confirm to open a separate business. Inspect **Transfer record** on Overview, search the source rows and save a report.
4. Open an invoice to try a credit or correct an allocation. In Banking, choose **Correct links** to review two crossed matches.

The application, backups, opening schedules and exports are unencrypted. The optional Windows reader is experimental. Avoid live payroll records, customer data, real bank statements and live credentials. Preserve the original folder before converting any older ledger to format 4.

## Start with a practice company

1. Use the Windows ZIP linked above, or [build the portable edition from this source](docs/TESTING.md). GitHub's source archives omit the runtime and launcher binaries.
2. Extract the **whole ZIP** into a new, writable folder on a trusted PC or USB drive. Open **Alder Portable** and double-click **Alder Books.exe**. Keep the small launcher window open.
3. Create a local login. Choose **Practice** and select a business. On **Overview**, choose **Run payroll** to review the five employees, hours and deductions. After posting, open a pay stub, review the next shift and choose **Prepare next payday**.
4. Use **Ctrl+K** to find records, tools and help. Press **F1** for guidance inside a form. The searchable offline handbook is included in the ZIP.
5. Use **Save copy** for a separate backup. Sign out, close the browser tab and choose **Back up & exit**. Wait for the launcher to close, then use Windows to safely eject the drive.

**Keeping older books?** In the old launcher, choose **Save copy**, then **Back up & exit**. Preserve the original folder. Follow [Start Here](packaging/Start-Here.txt) before starting the new version. Versions 0.4.0 and 0.4.1 share ledger format 3. All earlier formats require conversion on a copy. [Recovery instructions](packaging/Recovery.txt)

**Using an earlier practice company?** Choose **Open a stocked copy**, then **Start practice**. This creates a separate book. Your earlier entries and lessons remain in the original. **Reset practice** archives a book.

## Opening a larger company

For 20,000 ledger lines or more, Quick view displays bank balances, profit for the period, debit and credit totals and 100 ledger or audit records per page. Search by memo, journal or account, change the sort direction, or revise the dates and refresh. The audit trail includes all dates. **Open full workspace** loads all details for posting, printing and complete exports.

## What's ready on day one

Each of the 15 businesses starts with six months of records, 12 posted payrolls, 52 pay statements, 10 customers, 8 suppliers, 42 invoices, 29 bills and 23 supporting PDFs. Explore 21 tasks and 14 editable examples in the [Practice centre](docs/PRACTICE.md). Record a customer payment, turn a quote into an invoice or resolve the previous month's bank discrepancy.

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

[Build and test instructions](docs/TESTING.md) · [Previous release checksums](SHA256SUMS.txt) · [1.0 checklist](docs/RELEASE-CHECKLIST.md) · [Source history](docs/HISTORY.md) · [Reporting a concern](SECURITY.md) · [Contributing](App/CONTRIBUTING.md)

Alder is licensed under [AGPL-3.0-or-later](LICENSE). See the [full licence](COPYING), [icon attribution](App/licenses/Lucide.txt) and [runtime notices](packaging/notices).
