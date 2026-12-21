# Try a Sage 50 Canada transfer

Use fictional CAD data. Keep both sets of books separate. The first version targets a controlled opening balance and reference history. It does not convert an entire proprietary database.

## Rehearse the move

1. Choose **Import from Sage 50** on the first screen or in the business switcher. Choose **Try sample transfer**. Willow Rim Cycles in Edmonton supplies 13 fictional files.
2. Review the business, November 30, 2026 cutoff and nine account mappings. Post to individual accounts only. An opening balance represents the amount at the end of that date.
3. Check both sides of the trial balance against $9,070. Check the receivables, payables, inventory and bank totals against the lists. Read the warnings and compare the people and the records you expected. A balanced trial alone cannot prove an export is complete.
4. Confirm the transfer. Alder checks the same files and choices again and makes a verified local backup before writing a new company. Search for **winter overhaul** in the transfer record and save the report.
5. To retry immediately, open **Transfer record** on Overview. Type UNDO under the undo option. This archives the new company and preserves the audit trail. Changes in the company or access list can disable this option. Never restore the entire database just to undo one company.
6. Otherwise open Employees, inspect Mira Singh and check the pay terms. Try a customer receipt and a supplier payment. Confirm that each open item and the bank change once.

## Prepare fictional exports

Use the Canadian desktop program’s record export feature. Export each record class separately. Keep the original header and comma delimiters. Select the files together. Supported record classes are Accounts, Customers, Vendors, Employees, Inventory and Project. Review the detected type and record count for each file. Raw SAI, SAJ and CAB files are outside this workflow.

Additional schedules use the headers below. The wizard provides templates. Copy from the source reports at the same cutoff. Retain references, remove page headings and totals, and check the decimal values before loading. Use ISO dates to avoid ambiguity.

| Schedule | Header |
|---|---|
| Trial balance | account,debit,credit |
| Open items | type,party,reference,issued,due,outstanding |
| Stock balances | item,units,value |
| Pay setup | employee,code,basis,rate,overtime,cycle,hire,province,job,category,method,vacation,sick |
| Payroll history | employee,pay date,reference,gross,deductions,employer,net |
| Journal history | reference,date,kind,description,account,debit,credit,dimension |
| Bank statement | date,description,amount,reference |

- Enter outstanding amounts only for unpaid invoices and bills. The issue date stays visible. The amount shown for an opening item is the unpaid amount on the transfer date, which may differ from the face value. The bank statement is for matching. Opening balances come from the trial or complete journal movements. Never enter the same balances again as an opening journal.
- The inventory list identifies items. The stock schedule supplies quantities and values. Check physical units and cost.
- Employee records without matching pay setup remain pending. Verify prior pay, leave hours, elections, payroll liabilities and year-to-date limits separately. Prior payroll rows are reference data. They do not establish validated tax settings.
- Check each journal balances, then compare every account with the independent trial balance. Original journal lines remain searchable. The opening posting avoids double counting. Previous reconciliations, attachments, loan and depreciation schedules, currency conversions and filing history require separate work.
- Use the optional Windows reader only with a compatible existing 64-bit ODBC test data source and a read-only test user. It requests supported lists only. No live Sage instance has been validated. File transfer works independently of this reader.

## Privacy and recovery

Use synthetic values throughout, including free text. The transfer discards specified sensitive columns, but other personal details can remain in the file. Local data, archived books, exports and backups are unencrypted. A checkpoint includes other businesses in the same database. Keep it private.

[Sage Canada record formats](https://help-sage50.na.sage.com/en-ca/core/2026/Content/Import_Export/ImportingInformationFormattedSage50.htm) · [Sage third-party data access](https://help-sage50.na.sage.com/en-ca/core/2026/Content/System_Settings/Security/UseThirdPartySoftwareWithSage50Data.htm)
