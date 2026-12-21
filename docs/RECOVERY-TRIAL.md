# A recovery exercise for the evaluation copy

Use only the supplied fictional records. None of the files in this exercise has application-level encryption. A login limits access in Alder. Possession of a drive or backup still exposes the file.

## What needs protection

| Location | What it can contain | Recovery trial |
|---|---|---|
| Books/Alder.sqlite3 | Every company, account, unfinished entry, login, transfer history and attachment in the same file | Restore to a fresh folder. Check two companies, one saved draft and a supporting PDF. |
| Books/Before-Alder-050-* | The previous format before conversion | Keep it with the previous release. Reopen a separate copy with the original reader. |
| Books/Before-Sage-* | All companies immediately before an import | A whole-file restore could roll other companies back. For an unchanged transfer, use its owner-only archive option instead. |
| Backups and Save copy | Whole ledgers, including archived companies | Preserve a separate verified copy. Repeated exits on one day replace the daily snapshot. |
| CSV, browser downloads and transfer reports | Names, amounts and historical records | Use a private test folder. Account for exports and the original source files separately. |
| Print destinations | Preview files, PDFs, print queues and hard copy | Use fictional reports. Check the selected printer, retrieve printed pages and include saved PDFs in the inventory. |

## Trial procedure

1. Use a trusted test PC and a new, writable private folder. Keep the original ZIP and previous installation separate. Protect the drive and backup location with independent storage controls.
2. Create a fictional company. Enter a distinctive journal and save a separate unfinished entry. In another company, open a supporting PDF and note the invoice reference. Save each trial balance.
3. Choose **Save copy**, save it away from the working folder, then choose **Back up & exit**. Wait for the launcher to close.
4. Restore that copy to a fresh folder using [Recovery](../packaging/Recovery.txt). Confirm the old folder is unchanged. Verify the total, the draft, the PDF bytes and sign-in after restarting.
5. Record separately whether the recovery happened on a different device. Reopening another folder on one test machine only establishes path portability.

Never rely on this build for private records or a production recovery plan. Application-level encryption, key recovery, a physical USB interruption trial and an independent security assessment remain open.
