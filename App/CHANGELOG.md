# 0.5.0 · Sage 50 Canada and accounting corrections · evaluation candidate

- Preview an import into a separate company, compare controls, inspect source history and archive an untouched transfer. Try the Willow Rim Cycles rehearsal first.
- Protect later sales tax settlements. Keep outstanding practice work visible across a split run. Calculate the practice answer from the selected dates. Review similar bank rows together.
- Correct matched pairs, move payments and account for supported credits and stock returns with a reason. Review leave before repeating a split payment.
- Print report context on subsequent pages. Find the transfer guide in Help. Keep a backup before converting to ledger format 4.
- Use fictional records only. Check the release notes and test status before evaluating.

# Change history

## 0.4.1 · 20 December 2026

- Rebuild all 15 training companies with 75 fictional employees. Each has six months of work, 12 completed payrolls, 52 pay statements, 10 customers, 8 suppliers and a current pay period ready for review.
- Inspect the pay register, approve time, post a full or partial roster and prepare later periods without resetting. Use the current Canadian calculation where available and labelled sample registers elsewhere.
- Fill the remaining books with customer and supplier transactions, open and converted orders, credits, tax payments, loan instalments, card activity, stock, recurring work, budgets, private drafts and source PDFs.
- Add 14 prefilled examples, 21 task links, a month-end exercise and guided help. Open a separate stocked copy from older scenarios without changing their entries.
- Keep ledger format 3 and include the local runtime. Use fictional information only.

## 0.4.0 · 20 December 2026

- Open the original purchase and attach a receipt without adding a payment or expense. A draft closes only after a successful, confirmed attachment. Cancelling, a stale edit, a repeated file or a bad upload keeps the saved work.
- Review a supplier's similar references across bills and paid expenses, including differences in spacing, punctuation and case. Record why separate purchases are distinct and see the linked decision on both documents.
- Require a review for every cutoff. Show recent journals, refresh after a change and recheck blockers when signing. Keep both approval records on a time correction. Keep catch-up depreciation in the first open month.
- Check the statement memo and reference for conflicting cheque numbers. Retain the numbers, selected replacement and reviewer evidence.
- Upgrade a verified copy of format 1 or 2 to format 3. Previous releases cannot open the new format. New constraints protect links between purchase receipts and their journals.
- Keep this evaluation build on a trusted computer with fictional data. Books, attachments and backups remain unencrypted.


## 0.3.3 — 20 December 2026

- Add six Alberta training companies, 30 fictional staff, six months of events, five month-end checks per company and six company questions.
- Bind closing approval to the reviewed records and check recurring plans, unposted depreciation, unfunded leave and unclosed years. Keep original journals when repairing approved time and missed asset charges.
- Add grouped deposits with optional fees, cheque identity checks and cash reconciliation reports. Flag potential duplicate purchases.
- Follow contact terms until overridden, protect partial journals, include CSV filters, search displayed amounts and preserve final movement totals.
- Upgrade a copy to format 2 after making a verified checkpoint. Scan for duplicate supplier numbers and compare company histories. Data remains unencrypted.

## 0.3.2 — 20 December 2026

- Review pending hours and statement rows before locking a period or closing the year. Recheck at confirmation. Resolve earlier stranded records with a separate authorized action and reason.
- Close larger charts in one transaction. Manual journal limits stay in place.
- Check dated leave and service periods. Record approved advances and offset the scheduled award.
- Preserve supplier bill numbers and show the existing bill for a duplicate. Show later receipts and payments when viewing an earlier balance.
- Hold imports covered by a finished statement. Record reviewed decisions and distinguish a replacement cheque from its voided original.
- Add automated ledger, upgrade, browser and PDF checks. The database schema remains at version 1. Keep an unmodified backup when upgrading.

## 0.3.1 · 20 December 2026

- New payroll cheques each have a bank line. The report uses statement dates and the selected cutoff. Earlier batches retain their original accounting.
- Hourly work, overtime and paid leave follow effective dates. Salary exceptions require a documented manual decision. See PAYROLL.md.
- Sales, Purchases and global search reopen unfinished documents by user and business. Save explicitly. Successful posting consumes the draft in the same transaction.
- Customer printouts omit internal tax evidence and journal links. Invoice balances follow report dates and the document reference repeats on long printouts.
- Banking flags reused references with changed details and accepts larger statement reconciliations. CSV imports still allow 500 rows per file.
- Manual locks protect year-end closing. Attention links go to relevant filters. Report sorts retain totals and keyboard focus. The mobile drawer returns focus to Menu.
- Added regression tests, the full licence in COPYING and searchable help. See PORTABLE.md for test scope.


## 0.3.0 · 17 December 2026

- Added the Cheques workspace, per-bank alignment, plain-paper tests, payroll and vendor advice, batch reservations, print requests, status, void and replacement history. Printing uses existing disbursements.
- Added CRA Tax Update with bundled T4127 editions 122 through 124, optional online checks, local import and export, reviewed installation and version history. See PAYROLL.md for coverage.
- Added employee Canadian payroll elections, opening balances, regular pay calculations, a printable breakdown and the Canadian deductions report. Manual and external-register options remain available.
- Added context help, search destinations, worked examples and upgrade tests. No database schema conversion. Back up and extract separately.
- Evaluation build for fictional data. Live Canada.ca retrieval and physical cheque stock were not verified in the test environment.

## 0.2.0 · 17 December 2026

Built from the 15 December 2026 portable release. Schema 1 remains unchanged. Use a separate verified backup in a freshly extracted folder. Keep the previous application and original database. Older versions do not understand the added records.

- Employee files, versioned pay terms, private attachments, notes, time decisions, signed leave changes and individual payroll. Company owners control employee permission for bookkeepers and reviewers.
- Pay-run previews, approval checks, immutable pay detail, pay statements, reversals under limited conditions and new employee reports. Existing group journals stay separate.
- Global local search across available record types and guides. F1 field guidance and in-app destinations. The printed handbook combines both countries.
- Versioned contact details and statements, quotes, sales and purchase orders, full conversion, itemized invoices, bills and expenses, discounts, account allocation and transfers with fees.
- Fixed-input draft and recurring templates. Each occurrence needs manual posting. Scheduling supports month-end dates, skip and stop.
- Additional reports, CSV and macro-free XLSX exports, including role-checked full workbooks.

### Evaluation boundary

The portable release remains intended for fictional records. An employee file is a working profile and only accepts four-digit endings in government and bank reference fields. No full payroll onboarding, tax calculation engine for wages, automatic deductions, remittance submissions, bank transfers, benefit administration, ROE, T4, W-2, direct deposit, live feeds, full consolidation or automatic statutory updates. The tax centre applies approved combinations on one exclusive base, with one treatment per document. Payroll runs support up to 40 individuals and use explicitly supplied deduction and employer amounts. Salary uses fixed cycle divisors. Proration and split rates need reviewed adjustments.

Search is local to permitted company data. It excludes file contents, authentication secrets and employee ID endings. Report rows use the active dates. The offline database, attachments, backups and exports are unencrypted. General ledger amounts and dimensions remain visible to company users. Use neutral codes for payroll dimensions. Keep the device private and retain separate backups. No production, compliance or security certification is claimed.

### Test coverage

Run the isolated unit suite as documented in PORTABLE.md. The tests cover transactional posting, permissions, reversals, workbooks, item rounding, schedule dates and company isolation. tests/upgrade.py accepts a trusted 0.1 portable ZIP and a trusted 0.2 ZIP, using temporary copies only. The browser test covers a sample company, employee and pay statement, help, search, invoice conversion, contact changes, transfer, recurring journal, workbook export and a narrow layout. See PORTABLE.md for device test limits.

## 0.1.0 · 14 December 2026

Initial local evaluation release. Schema 1. Adds the scoped journal kernel, immutable source events, practice and client ledgers, workflow review, dated reports, manual tax versions, operations schedules, CSV imports, snapshots and tests. See docs/14-register.md for the supported subset and remaining work. No prior version or public deployment exists.
