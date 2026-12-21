# Payroll in Alder Bookkeeping 0.5.0

All 15 stocked companies use fictional employees. The register can use dated Canadian calculations where supported. Québec, US, split remainders and unsupported periods require manual review. Never rely on these examples for live withholding. Check unpaid shifts after a split. Confirm any extra leave credit against the employer’s policy. Imported payroll history is reference data. Review pay terms, year-to-date amounts, remittances and elections separately before attempting a practice payroll. Opening leave starts on hire. After termination an authorized final adjustment requires evidence. Closing reviews account for approved unpaid leave using the balance at cutoff, before an unposted run's credits. Use a verified dated advance or a linked time correction when appropriate. A replacement cannot precede the cancellation date. The payment history keeps the original, cancellation and replacement.

## Periods and recovery

Review pending time before the owner locks the month or closes the year. A locked pending record from an older file appears in Employees under Timesheets. An owner or reviewer with employee access can approve or reject the original hours with a reason and confirmation. Approval leaves the period locked. Use a valid open pay date. A rejected day stays in history. Recovery cannot replace hours or post new time in a closed period.

Employee dates must cover pending, approved and paid work. Check those dates before editing a hire date or last day. The employee leave grid uses the reporting cutoff. A pay run separately checks the pay date, the credit earned on that run and later commitments. From Time & leave, an authorized reviewer can move part of a scheduled award to an earlier open date. Alder records a positive adjustment and an equal deduction on the original award date. Check both dates and review the changes again after reversing pay. Historical entries retain their recorded dates.

This Windows evaluation build is for fictional records. The database, drafts, backups, payroll documents and exports are unencrypted. No independent payroll certification or physical printing approval is included.

## From time to payment

1. On Employees, open a file and check Pay & tax. Use Edit profile to record a rate change and the first work date at the new rate. Dates for new pay terms must be chronological. A phone or address edit needs no rate date.
2. Record time by work date. Approve it in Timesheets. A pending time entry prevents posting. Check leave balances and the accrual for this run.
3. On Payroll, select the employees, work period, pay date and bank. Enter manual figures from a verified register or choose the supported Canadian calculation. Check both employee deductions and employer contributions.
4. Compare the preview and pay statements with the expected amounts before posting. Posting creates accounting entries. Payments, government remittances and filings are separate actions outside Alder.
5. For Cheque, number and inspect the sheets in Cheques. Each newly posted paper payment has a separate bank movement. Banking can match two cheques from one run on different statements. Use the Cheque register report for a historical reconciliation cutoff.

A payment method or employment region change still uses the latest profile value. Check those fields before paying an earlier period. Older versions did not store effective dates. The last undated terms are the opening rate for unpaid hours. Historical posted entries remain as recorded. Earlier combined bank movements cannot be reconciled individually by upgrading.

## Gross pay

Hourly wages are calculated separately for each effective rate segment. Each segment uses regular hours times the hourly rate, paid leave hours times that rate and overtime hours times the overtime rate. The components are rounded to cents. Four hours at 20 plus four at 25 gives 180 before deductions.

Salary starts at annual salary divided by the period count. Manual defaults are 52, 26, 24 or 12. Regular work periods are seven days, fourteen days, first through fifteenth or sixteenth through month end, or a whole calendar month. A verified manual register and written reason are required for irregular salary periods. Choose full or adjusted pay. For example, an expected 200 against a full 2,000 instalment needs a signed adjustment of -1,800. A salary change within the run requires reviewed adjustment or separate periods. A change of pay basis or frequency requires separate periods. Verify accruals when using more than one run.

## Canadian calculation scope

The implementation in alder/canada.py models a limited set of regular CAD payroll cases outside Quebec with T4127 Option 1, including federal and regional income tax, CPP, CPP2 and EI. It selects the table by **pay date**. Use the setup on Pay & tax to review region of employment, TD1 claim amounts, periods, exemptions and year-to-date amounts. A blank claim and an explicit zero have different meanings. Tables do not determine an employee's individual elections or service history.

The shipped datasets in alder/t4127.json have these supported date ranges. They are implementation limits, independent of later revisions by the publisher.

| Edition | First pay date | Last pay date |
| --- | --- | --- |
| 122 | 2026-01-01 | 2026-06-30 |
| 123 | 2026-07-01 | 2026-12-31 |
| 124 | 2027-01-01 | 2027-06-30 |

Use Overview, then CRA Tax Update, to inspect sources, check online or import a supported file. A reviewer or owner compares the data before installing an update. Unknown formula editions require an engine review. A failed online request does not authorize a new table. No rate subscription is required. Source URLs for each edition are stored in the bundled dataset. The reference index is https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas.html

Quebec, US payroll, bonuses, irregular salary, unsupported benefits and complex changes require separate review and manual entries. Entering manual payroll before another automatic run may require refreshed opening amounts. Alder cannot issue T4 or W-2 filings, remit money, initiate bank transfers, sign cheques or confirm physical print results.

## Corrections

A later change cannot silently reprice posted time. Check the latest run, authority, later activity, remittances, locks, banking and any outstanding cheque before considering reversal. Voiding a sheet retires a number. It does not cancel payment at the bank or reverse a journal. If a correction is blocked, preserve the original history and seek an independently reviewed adjustment.
