**Alder Bookkeeping 0.5.0 BETA** is our first beta release. It brings together 15 stocked practice companies, payroll exercises, accounting corrections and a guided transfer from Sage 50 Canada (Simply Accounting).

**[Download the portable Windows x64 ZIP](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/download/v0.5.0/Alder-Bookkeeping-0.5.0-Portable-Windows-x64.zip)** · [Offline handbook](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/download/v0.5.0/Alder-Bookkeeping-Guide-0.5.0.html) · [SHA-256 checksums](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/download/v0.5.0/SHA256SUMS.txt)

> [!IMPORTANT]
> Use fictional records only while we test this beta. The Windows launcher is unsigned. Books, attachments, exports and backups are unencrypted. Payroll and tax calculations still need independent validation before live use.

## Get started

1. Extract the entire ZIP into a new writable folder on a Windows x64 PC or USB drive. The ZIP includes its own runtime and works offline.
2. Open **Alder Portable** and double-click **Alder Books.exe**. Keep the launcher open while you work in your browser.
3. Choose **Practice** and open **Juniper Design Co.** in Edmonton. Select **Run payroll** on Overview to review hours, deductions and take-home pay for five employees.

## What you can try

- **Practice a full pay period.** Each of the 15 businesses includes six months of history, 12 posted payrolls, 52 pay statements and an open pay period. Complete a partial run and return to the remaining shifts.
- **Rehearse a transfer.** Choose **Import from Sage 50** and **Try sample transfer**. Review the 13 fictional Willow Rim Cycles files and check for $9,070 on each side of the trial balance. Confirmation creates a separate company.
- **Correct everyday mistakes.** Reassign a receipt or bill payment, swap two eligible bank matches, handle a partial credit or record a stock return with a reason. Review the resulting audit trail.
- **Review larger books.** Use Quick view for balances and paged ledger or audit results. Printed reports repeat company and date details across pages.

The transfer wizard accepts supported exports and schedules. It cannot open raw SAI, SAJ or CAB files. Imported payroll and journals are reference history. Review employee pay settings separately. The optional direct reader has only been tested with synthetic data.

## Upgrading an older practice book

Choose **Save copy** and **Back up & exit** in the old launcher. Keep that folder untouched and follow the [upgrade instructions](https://github.com/UltraFictiOn420/alder-bookkeeping/blob/v0.5.0/packaging/Start-Here.txt) with a copy. Version 0.5.0 converts older ledgers to format 4. Earlier versions cannot reopen the converted copy.

## Verification

[All 145 application tests passed](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50721434394) using the bundled runtime. A [separate Windows check](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50721302776) verified the 170 archive entries, launcher, backup and shutdown.

The portable ZIP is 8,680,984 bytes. Its SHA-256 is `0a7fb860291e72a5fbff6762240ddfd25735dce314430ddae9849e2db8dbd545`.

[Practice guide](https://github.com/UltraFictiOn420/alder-bookkeeping/blob/v0.5.0/docs/PRACTICE.md) · [Sage 50 Canada guide](https://github.com/UltraFictiOn420/alder-bookkeeping/blob/v0.5.0/docs/TRANSFER.md) · [Test results and limits](https://github.com/UltraFictiOn420/alder-bookkeeping/blob/main/docs/TESTING.md) · [Windows build](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50714959851)
