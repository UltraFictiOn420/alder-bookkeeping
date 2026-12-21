# 0.5.0 evaluation gate

The 20 December 2026 independent review of 0.4.1 sets the retest scope. The following are changes to test, not an independent approval. Keep fictional data until the recorded evidence is complete.

| Finding | What to check |
|---|---|
| F01, F17 | All six orderings of the three dated remittances. Earlier entries cannot consume later liabilities or recoveries. An existing excess blocks closing. Check the zero-cash offset. |
| F02 | Pay one day for Jamie. Ten unpaid shifts must remain visible. Finish the roster and the split, reverse it and recheck. |
| F03 | Compare the dated exercise with revenue after a cash sale, credit and reversal. |
| F04 | Compare combined and split imports. Keep genuine repeated amounts, capture decisions and replay a file without duplicating cash. |
| F05 | Swap two equal, one-to-one matches on an unlocked statement. Preserve the original links, reason and checks on later statements. Excludes numbered cheques and grouped matches. |
| F06 | Reassign an entire domestic receipt or bill payment between open documents for one party. Check both sides before and after. |
| F07, F12 | Try a partial credit on a domestic single-line document with one ordinary tax at most. Resolve a paid supplier credit once. Check a complete stock return at recorded issue cost or keep damaged goods expensed. Split physical returns remain outside scope. |
| F08, F09 | Reverse latest active payroll before remittance, verify hours and leave, then inspect a split-cycle credit. An explicit per-payment policy remains available. |
| F10, F11 | Correct a rejected journal and submit once. Check compact layout and repeat company, period, currency and headings on every printed page. |
| F13 | Format 4 requires 0.5.0. Preserve a separate checkpoint and test downgrade refusal on a disposable copy. |
| F14 | Open. Unencrypted data and backups. See the [file inventory and recovery exercise](RECOVERY-TRIAL.md). No production privacy or access assurance. |
| F15 | Opening a book with 20,000 or more lines shows Quick view. Check the bank, period profit, trial controls, ledger and audit pages in both directions. Verify the full workspace separately for exports. Full workspace still loads the entire history. |
| F16 | Check the visible task count against the live list, handbook, payroll scope and upgrade instructions. |
| F18 | Follow the Québec manual deduction guidance and recheck unsupported cases. |

Run [the acceptance gates](TESTING.md). An independent payroll review, tested off-device recovery, physical media and printer trials, and observed users are still needed.

---

## Prior release record

# Alder 1.0 acceptance record

**20 December 2026 · 0.4.1 evaluation · Hold 1.0**

Six of 32 core checks have evidence. The remaining 26 core checks are open. Four more checks await a scope decision. Only a recorded decision can add or exclude these four. Existing data still needs a supported way to open or migrate it. No scope decision has been assumed.

[Reproduce the tests](TESTING.md) · [Archive digests](../SHA256SUMS.txt) · [Month-end comparisons](monthly-checks-0.4.0.csv) · [Previous 48 findings](ROADMAP.md)

## 0.4.1 · Practice companies

All 15 [practice businesses](PRACTICE.md) passed payroll and month-end checks with their own customer, supplier, bank and employee histories. The [Windows tests](TESTING.md) also cover opening a stocked copy without changing prior practice work or a separate client book. D06 remains open for observed sessions with users.

## 0.4.0 · Accounting integrity

The automated results below cover specific examples. The [acceptance tests](../App/tests/test_phase_a.py) verify saved results after reopening. Separate [browser sessions](../App/tests/regression/phase_a.cjs) ran as an owner and a bookkeeper. The operating system was Windows x64 build 26300 with Chrome 159. Test data were fictional.

| ID | Observed result after the test |
|---|---|
| A01 | Both closes stopped at missing March depreciation. The first open month recorded two $100 charges, leaving $900 on the $1,200 asset in April. The March ledger was unchanged. |
| A02 | Eight hours of unfunded vacation stopped closing. An authorized change after a legacy lock preserved both approvals. Six hours at $20 produced $120 gross once. |
| A03 | Both a missing review and a stale review failed. A $999 March invoice required a refresh. An April-only sale left the new review usable. A new unmatched bank row blocked confirmation independently. |
| A04 | The statement named void cheque 600. A restricted user could not resolve it. After evidence and reviewer approval only 601 cleared and cash fell once by $100. The print states were simulated. |
| A05 | [Older builds](../App/tests/upgrade_current.py) and [0.3.3](../App/tests/upgrade_040.py) refused the upgraded copy without changing its bytes. One $100 bill 001 and its attachment survived. A separate returned ledger exposed both conflicting references. A forced migration error rolled back. |
| A06 | An expense repeating paid bill VEN-90, including a spacing or case change, offered to link the receipt. One $100 purchase and one $100 payment remained, with zero due. A separate purchase required an explanation. A stale upload left the draft intact. |

## 0.5.0 · Portable records and recovery

These cases are open. Keep all real client, payroll and bank data out of evaluation builds.

- [ ] **B01** Protect ledgers, files and recovery copies. Check authorized and denied access. Document recovery, lost credentials and readable exports. Obtain independent review.
- [ ] **B02** Restore on another PC. Compare counts, balances, evidence and drafts. Reject a truncated backup without touching the working file. Identify the last verified backup and its location.
- [ ] **B03** Interrupt posting, backup and migration separately. Recover the last complete state or finish once. Confirm writes have stopped before ejection.
- [ ] **B04** Compare valid descendants with $110 and $140 cash, retain both histories and require a choice. Repeat all supported upgrades on copies.
- [ ] **B05 · Scope pending** Transfer one client from a two-company file. Verify its balances and approved evidence. Exclude unrelated users, private work and other books.
- [ ] **B06** Commission an independent assessment of the exact build and storage model. Track findings, repair serious defects and obtain independent retest evidence.

## 0.6.0 · Everyday bookkeeping

- [ ] **C01** Move a $40 receipt between two $100 invoices. Leave $100 and $60 open without moving cash again. Preserve the original, date and reason.
- [ ] **C02** Credit $20 of $60 due. Apply or refund a $25 concession on a paid supplier bill once.
- [ ] **C03 · Scope pending** Combine $10.50 including a fictional 5% tax with $4 exempt. Preserve line treatments and show $14 cost, $0.50 tax and $14.50 paid.
- [ ] **C04** Match two receipts to $100 or to $97 after one $3 fee. Split a $2,500 payroll clearance across two months without duplicating cash.
- [ ] **C05** Recognize two real $4 purchases sharing a reference. Reimport without another withdrawal. Review changed references and account for every row.
- [ ] **C06** Explain statement-to-book differences and corrections after sign-off. Keep earlier statements, reasons and recalculated later openings.
- [ ] **C07** Review March pay of $160 reversed in April before a second March payment. Show the possible $320 March total and link all events.
- [ ] **C08** Exercise hire and termination dates, a two-hour cap over split runs and a corrected March rate followed by a scheduled April rate.
- [ ] **C09 · Scope pending** Restore returned saleable goods to ten units worth $20. Distinguish a price adjustment and verify net cost.
- [ ] **C10 · Scope pending** Split a ten-unit order into four and six. Retain price, quantities and both invoices. Refuse an eleventh unit.
- [ ] **C11** Resolve $500 of recurring rent and a related draft without duplication or exposing private work.
- [ ] **C12** Verify $100 and $250 across two years. Record separate decisions or explicit combined approval. Confirm $350 retained.

## 0.7.0 · Usability and documentation

- [ ] **D01** Resume a March 12 invoice on fifteen-day terms. Verify March 27, manual override and reset.
- [ ] **D02** Exercise incomplete journals, Escape, save, restart, discard and error recovery across users and companies.
- [ ] **D03** Reconcile $60 outstanding at March end and $0 in April. Prevent repeated collection and preserve filter context and totals in exports.
- [ ] **D04** Check formatted searches, keyboard focus, fixed totals, shortcuts, 200% zoom and a 390-pixel viewport.
- [ ] **D05** Inspect seller details, payment instructions, terms and identifiers on a 60-line printout. Exclude private records.
- [ ] **D06** Test the offline setup, practice month, corrections and guide with users. Confirm source, licence and free operation.

## 0.8.0 to 1.0 · Validation

- [ ] **E01** Freeze scope, versions, hardware, tests and thresholds. Record exclusions, equivalents and reasons.
- [ ] **E02** Repeat all agreed financial and banking cases offline. The [five-year exercise](../App/tests/regression/five_years.py) already matched 120 month-ends across two fictional books, including 10 annual closes. Repeat for the frozen candidate.
- [ ] **E03** Time three repetitions each of opening, reporting, search and matching on a named computer and drive with 100,000 transactions and 501 equal amounts. Verify records after reopening.
- [ ] **E04** Obtain independent payroll and tax comparisons per supported rule, jurisdiction and date. Record sources and rounding.
- [ ] **E05** Observe novice and experienced participants. Require at least 95% correct unassisted completion and investigate every unsafe outcome separately.
- [ ] **E06** Check the exact package, supported upgrades, recovery, documentation and unresolved findings. Record a release decision only when all applicable results are supported.

Keep the original expected result and preserve evidence for each change. Reopen an accepted case when its workflow changes or a regression is found. Additional feature proposals stay separate from the frozen scope.

