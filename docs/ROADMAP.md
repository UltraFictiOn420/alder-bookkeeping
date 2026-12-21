# Improvement plan for Alder 0.3.3

Historical snapshot. See the [current 1.0 checklist](RELEASE-CHECKLIST.md) for the 0.4.0 accounting tests, [0.4.1 practice coverage](PRACTICE.md) and next phase.

20 December 2026 · 48 findings · **16 delivered**, **14 partial**, **18 planned**

Results describe specific tested cases. A partial item has both a working safeguard and an outstanding task. A planned item describes a future acceptance test.

## Next steps

1. Preserve the original evidence when correcting a completed match, duplicate purchase, misapplied receipt or partial credit. Reopen both affected periods and compare the ledgers.
2. In parallel, test restoring a separate copy, transferring a single company and recovering encrypted records. A full backup contains every company. Keep using fictional records.
3. Reconcile payroll, stock, project and cash balances after split cycles, retroactive pay changes, partial deliveries and returns.
4. Observe first-time users correcting an error. Measure time, requests for help and lost work. Repeat by keyboard and at 200% zoom.

This is the development team's assessment of the third review of 0.3.2. [Test notes](TESTING.md) describe the evaluation boundary. The [printable version](review-plan.html) opens offline in a browser.

## Entering purchases and collecting cash

| ID | Finding | Status | Result or next test |
|---|---|---|---|
| 01 | Terms on invoices and bills | Delivered | Terms follow the issue date until a manual override. Reset restores the calculated date. The browser test covered Net 15, a leap day and a reopened draft. |
| 02 | Private journals | Delivered | Escape offers to keep editing, discard or save an incomplete journal. A partial amount and project survived reopening. An unbalanced posting preserved the draft. |
| 03 | A simpler first month | Planned | Offer paid versus still owing at purchase entry. Guide a service business through opening cash, a sale, a purchase, a receipt and a first statement. Let the owner bring hidden tools back. |
| 04 | Practise a real correction | Delivered | Each Alberta business has a duplicate, a late receipt and a bank fee. Five checks read the resulting entries, matches and balances. A separate local question uses the company’s own records. |
| 05 | Move a misapplied receipt | Planned | Add a dated transfer with a reason between eligible invoices. A \$40 move must restore \$100 due on the first invoice, reduce the second by \$40 and leave the bank deposit intact. |
| 06 | Partial customer returns | Planned | Apply quantity and price credits to a partly paid invoice. A \$20 return against \$60 due must leave \$40. Refuse excess units and keep cash refunds separate. |
| 07 | Historical actions | Partial | Future documents reached from search lose payment and full-credit actions. Extend this to every action and save the previous date range when navigating back from a drill-down. |
| 08 | Customer invoice details | Planned | Store seller contact, terms and payment instructions with the issued copy. Reprint after an address change and check every page for the original reference and absence of private evidence. |

## Suppliers and statement imports

| ID | Finding | Status | Result or next test |
|---|---|---|---|
| 09 | Paid purchases entered twice | Partial | The app flags matching supplier numbers across bills and expenses. The server checks matching amounts and currency. A distinct purchase needs a reason. Add near-match checks and a linked repair for old duplicates. |
| 10 | Payment references | Partial | The payment form identifies the bank reference and explains reuse. Add bank-specific uniqueness and a direct link to the competing payment. Keep the new entry intact on a conflict. |
| 11 | Supplier credits | Planned | Create a \$25 concession after a \$100 payment. Let the clerk apply it once to the next bill or record a refund. Keep the original payment, supplier statement and cash history intact. |
| 12 | Mixed tax on one receipt | Planned | Support tax-inclusive and exempt lines together. With a fictional 5% example, split \$14.50 between \$14 cost and \$0.50 tax and preserve rounding per line. |
| 13 | Every imported row | Partial | The import receipt now counts added, duplicate and excluded rows. Add a reviewed way to retain identical genuine purchases, persist that decision on reimport and distinguish later holds. |
| 14 | Changed bank references | Partial | A single matching date, memo and amount under a new reference requires a decision. Multiple similar rows get a warning. Add side-by-side file provenance and persistent duplicate links. |
| 15 | Many equal amounts | Delivered | 501 rows loaded with no automatic selection in the equal-value test. The search picker shows up to 50 candidates at a time. Keep a keyboard and timing check in every release. |
| 16 | Different bank file formats | Planned | Save column order, date convention and debit direction by bank. Preview dates and signs. Split an oversized import into batches with a single row count and signed control total. |

## Cheques, deposits and approved hours

| ID | Finding | Status | Result or next test |
|---|---|---|---|
| 17 | Voided cheque numbers | Delivered (0.3.2 blocker) | An explicit conflicting number prevents a silent match. An owner or reviewer must confirm the selection with evidence. Tests verified rejection, a recorded exception and one cash movement. |
| 18 | Bank access without payroll | Delivered | Restricted users get cheque identifiers without employee files. With two equal payments, the test cleared 601 alone and checked that the employee name was absent. |
| 19 | Older combined payroll | Planned | Keep the historical \$2,500 cash line and add allocations. Clear \$1,000 in March and \$1,500 in April without posting cash again. Recheck the March register after April closes. |
| 20 | Grouped deposits and fees | Delivered | The independent gross deposit test passed. Chrome also matched \$40 plus \$60 less a \$3 fee to \$97. An incorrect ending balance rolled back the fee and all new matches. |
| 21 | Leave before closing | Delivered (0.3.2 blocker) | The cutoff checks approved vacation and sick hours against available leave. A reviewer can correct the classification or authorize an advance against a dated award. Unposted credits are excluded. |
| 22 | Approved hours after a lock | Delivered | A reviewed correction preserves the original row and identifies the effective date. Six hours at \$20 produced \$120 once. A stale correction or change to paid time was rejected. |
| 23 | Leave before hire | Delivered | Opening hours begin on the hire date. Future hires are absent from earlier leave reports. The cutoff report labels people whose last day has passed. |
| 24 | Leave outside service | Partial | Routine pre-hire changes are refused. Post-employment adjustments need senior access, confirmation and evidence. Add a distinct opening correction that preserves the original hire record. |

## Payroll, stock and project work

| ID | Finding | Status | Result or next test |
|---|---|---|---|
| 25 | Overlapping replacement pay | Partial | A replacement must follow or coincide with its cancellation date. Links to the original and cancellation are stored. Add a side-by-side preview of both periods before posting. |
| 26 | Two views of payroll time | Planned | Separate status on the report date from current status. A March payment cancelled in April must still read paid for March while showing a link to the later cancellation. |
| 27 | Leave on split pay runs | Planned | Offer a per-cycle cap, hourly accrual or per-run credit. On a two-hour cycle policy two half-runs must earn two hours altogether. Show earlier credits before approval. |
| 28 | Missed pay rate changes | Planned | Insert a March change before a scheduled April raise. Show both versions and recalculate only unpaid work. Prepare a reviewed adjustment for any already paid difference. |
| 29 | Returns and stock | Planned | Ask whether goods went back to stock, were damaged or received a price-only credit. A resalable two-unit return must restore ten units worth \$20 and reverse the \$4 cost once. |
| 30 | Part deliveries | Planned | Track quantities by order line. Convert four units, then six at the agreed price, show both invoices and reject an eleventh. Cancellation must leave the remainder traceable. |
| 31 | Several jobs in a day | Planned | Split one approved day across projects. A three-hour and five-hour allocation must pay eight hours once and split the cost correctly. Require fresh approval after a change. |
| 32 | Planned cash flow | Planned | Show expected receipts beside a scenario with a 30-day customer delay and a proposed pay run. Change the forecast without altering posted cash, aging or the trial balance. |

## The month-end review

| ID | Finding | Status | Result or next test |
|---|---|---|---|
| 33 | Depreciation at close | Delivered (0.3.2 blocker) | Both month-end and fiscal closing check charges due through the last day of each month. Review shows the asset and amount. The final transaction repeats the check. |
| 34 | Assets already stranded | Delivered | An authorized catch-up records the missed month and open posting date. A \$1,200 asset reached \$900 after April, then \$800 in May. The March ledger stayed intact. |
| 35 | Recurring work at cutoff | Partial | A due recurring plan appears by name and blocks confirmation until processed. Posting and skipping with a reason are available. Add deferrals and links to existing bills. |
| 36 | Draft obligations | Partial | The preparer sees a count of their private drafts in the review. Add permission-aware handoff reminders and a way to associate related work without double-counting or exposing private content. |
| 37 | What the owner reviewed | Delivered (0.3.2 blocker) | The interface requires a review identifier for the cutoff. A second session’s \$999 sale stopped confirmation. A decision change also required review. A separate April journal left March usable. |
| 38 | Bank and ledger differences | Partial | Bank to books lists statement cash, outstanding amounts and the difference. Outstanding bank items identifies late entries on new statements. Add supporting explanations and explicit approval for unresolved items. |
| 39 | Incorrect completed matches | Planned | Add a dated replacement statement with immutable links to both versions. Reinstate a missing \$12 item without erasing the old close. Distinguish a \$25 timing decision from an actual omission. |
| 40 | Several unclosed years | Delivered | The owner sees outstanding years and must close the earlier year first. The test preserved \$100 of retained earnings at the first cutoff and \$350 cumulatively at the second. |

## Reports and portable copies

| ID | Finding | Status | Result or next test |
|---|---|---|---|
| 41 | A reproducible budget | Partial | The approval records budget IDs and blocks target changes behind the lock. A \$90 result still compared with \$100 after a rejected \$9,000 revision. Add separate revised scenarios alongside the signed baseline. |
| 42 | Filtered reports | Partial | Visible-row CSV exports identify the company, dates, account, text filter, sort order, count and time. Add an exported control total and equivalent visible versus full choices in the workbook. |
| 43 | Displayed values and totals | Delivered | A formatted 60.00 found its ledger amount, and Net movement remained last in both sort directions. Keep keyboard and locale-specific examples in the browser suite. |
| 44 | Narrow screens | Partial | The sales and purchase lists compact around reference, balance, due status and action. Sales fit at 390 pixels. Complete the same checks on remaining tables at 200% zoom. |
| 45 | Older programs and new files | Delivered (0.3.2 blocker) | An upgraded copy uses format 2. Both previous portable versions refused it. A deliberately duplicated 001 in a returning older copy triggered a warning. Resolve genuine duplicates from the verified source. |
| 46 | Divergent copies | Partial | Settings can compare company records from two descendants and export differences. A test distinguished \$110 and \$140 with equal journal counts. Add parent snapshot identity, guided restore and branch selection. |
| 47 | One-client handoff | Planned | Build a separate file with only one client, a new owner and approved evidence. Check for other client names, private drafts, former credentials and sessions. A whole-file backup remains unsuitable. |
| 48 | A lost USB drive | Planned | Use an established, independently reviewed encryption implementation for the working database, attachments, temporary data and backups. Test lost credentials and a second authorized person restoring on another trusted PC. |
