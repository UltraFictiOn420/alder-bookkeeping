// Local, searchable field and workflow reference. No user data leaves the browser.
import {S,can,senior,owner} from './ui.js'
const fields=`
frequency|Recurrence frequency|Once keeps a single draft. Recurring schedules advance from the initial date after each post or skip. Short months use the last valid day.
first|Legal first name|Use the given name that belongs on the employee record. Put a nickname under Preferred name.
last|Legal last name|Use the family name for payroll. A change creates a new profile version.
middle|Middle name|Optional additional legal name or initial.
preferred|Preferred name|Nickname or chosen name to help your team find the right employee.
pronouns|Pronouns|Optional form of address. Include only information the employee has shared for this purpose.
birth|Birth date|Must precede the hire date. Leave blank if unnecessary.
email|Email|Use a single contact address such as pat@example.com. Saving it sends no email.
phone|Phone|Enter the best contact number, with an extension if needed.
mobile|Mobile|Optional cell number including area code.
street|Street address|Building number and street, separate from the unit.
unit|Unit or suite|Apartment, suite, room or floor number.
city|City|Municipality or town for mail delivery.
homeRegion|Home region|Residential province, territory or state. Set the employment region separately.
postal|Postal or ZIP code|Include leading zeros and any necessary spaces.
homeCountry|Home country|Mailing country for the residential address.
emergencyName|Emergency contact|Person to reach in an emergency. Use fictional names while testing.
emergencyPhone|Emergency phone|Include the area code for the emergency contact.
relationship|Relationship|How the contact knows the employee, such as sibling.
job|Job title|Position shown in the directory, for example office coordinator.
department|Department|Team or business unit. Search by the team name to find coworkers.
manager|Reports to|Supervisor name. This label does not grant system privileges.
location|Work location|Office, store, branch or remote work site.
costCentre|Cost centre|Default payroll dimension for wage and employer expense lines. Match the spelling used for department reports.
provider|Payroll provider reference|External roster alias. Never enter a password, bank number or full government ID.
benefitPlan|Benefits plan|Plan name for reference. Enter actual contributions per pay run.
filingStatus|Filing status|Record the reviewed form status for reference. This does not determine deductions.
taxLocality|Tax locality|Applicable payroll district, municipality or local tax jurisdiction for reference.
hire|Hire date|First day of service. Time and the whole payroll period must fall inside employment dates.
end|Through or last day|Inclusive end of a report, tax version or work period. A terminated employee needs a last day.
start|From|First included day. For pay, choose a period with no overlap with another run for this employee.
reviewDate|Next review date|Optional personnel follow-up date. Create a task if someone should check it.
status|Employment status|Active, on leave, inactive or terminated. Inactive blocks payroll. Check last work dates for final pay.
category|Category|Choose the employment arrangement or file classification shown for this record. This label does not calculate benefits.
basis|Pay basis|Hourly uses approved time. Salary divides annual pay by the number of periods in the selected cycle.
cycle|Pay frequency|Weekly uses 52 periods, biweekly 26, twice monthly 24 and monthly 12. Review exceptions manually.
method|Payment method|How pay was delivered, such as cheque or direct deposit. No banking instruction is transmitted.
otRate|Overtime hourly rate|Enter the final currency amount per overtime hour, for example 36.75. Required for overtime pay. This is not a multiplier.
standard|Standard weekly hours|Usual hours for reference. Hourly earnings depend on approved time.
vacationCredit|Vacation earned|Decimal hours added by this pay run. The profile holds the default. Change the run for one-off accruals.
sickCredit|Sick time earned|Decimal sick hours to add for one run. Use zero when no entitlement is earned.
openingVacation|Opening vacation|Unused vacation hours at setup. After saving, use Adjust hours with a reason.
openingSick|Opening sick hours|Unused sick time at setup. Only the starting balance is entered here.
federalForm|TD1 or W-4 received|Date the federal withholding form was received. Keep the original in an appropriately protected system.
regionalForm|Regional form received|Date of the provincial, territorial or state payroll form, if applicable.
govLast|SIN or SSN ending|Exactly the last four digits, or leave blank. Never enter a full identifier.
bankLast|Bank ending|Last four digits only. This reference cannot initiate direct deposit.
change|Reason for change|Explain an amendment such as a promotion. Earlier versions remain available under Changes.
regular|Regular hours|Decimal hours at the hourly rate. Enter 7.50 for seven and a half hours.
overtime|Overtime hours|Hours already classified as overtime. Exclude them from regular hours to prevent double counting.
vacation|Vacation taken|Paid leave hours drawn from vacation. Included in salary and paid at base rate for hourly staff.
sick|Sick time taken|Paid hours drawn from the sick balance at posting.
hours|Signed hours|Use 2.50 to add or -2.50 to remove hours. A balance cannot become negative.
decision|Time decision|Approve verified hours or reject and re-enter a wrong day. Review decisions are retained.
topic|Subject|Short searchable heading for a private employee note.
otherPay|Other earnings|Gross bonus or additional pay before withholding. Include an explanation.
adjustment|Signed pay adjustment|Positive increases wages and negative reduces them. Use a reviewed amount and explain it in the run.
name|Name or description|Label for the business, person, task, transaction or budget scenario. Use consistent, recognizable wording.
code|Account or employee number|Use a stable code. Account selection controls posting. Employee numbers accept letters, digits, hyphens, dots and underscores.
id|Linked record|Choose the source record by name and reference. Check the company if an expected item is missing.
kind|Type or class|Choose the correct document, accounting class or journal reason. Controls determine which accounts are available.
day|Date|Use the actual transaction, pay, service or effective date shown by the label. Locked periods cannot accept new postings.
ref|Reference|Distinct source number such as INV-1042. Use a new reference for a payment or correction.
memo|Description|What happened and why. This appears on the journal and is searchable.
tag|Project or department|Optional reporting dimension. Spelling and spaces matter. Use the same tag for related budgets and transactions.
account|Ledger account|Choose the code and name. Controlled balances are posted from their own workflows.
debit|Debit|Enter a positive amount on the left. An increase to bank cash is normally a debit.
credit|Credit|Enter a positive amount on the right. An increase to revenue is normally a credit.
amount|Amount|Enter money without a currency symbol or thousands separators, with at most two decimals. Use the currency specified on the form.
rate|Rate|Pay terms use an hourly or annual amount. Foreign transactions use functional currency per one foreign unit.
currency|Currency|The business has one fixed ledger currency. For a foreign document supply the exchange rate and source.
quote|Rate source|Identify the dated rate, provider or evidence for the currency conversion.
bank|Payment account or leave bank|Pick the bank, cash or eligible card that actually moved. For leave choose the vacation or sick entitlement.
country|Country|Canada and the United States have different region lists, tax options and payroll components.
region|Region|Choose the business, employment or supply jurisdiction indicated by the form. Confirm the correct region independently.
framework|Accounting framework|Reference label for the accounting policy. Review individual recognition and presentation choices.
structure|Legal structure|Entity type such as corporation, sole proprietor or LLC. Use the registered structure.
fiscal|Fiscal start|First month of the business year. July means the fiscal year ends in June.
classification|Tax classification|Reviewed entity or employment classification. No liability is calculated from this label.
locality|Local jurisdiction|Name the municipality, county or other applicable local area.
tax_area|Tax jurisdictions|Regions in which the business handles indirect tax. Review tax rules individually.
payroll|Payroll jurisdictions|Locations where payroll obligations have been identified. Does not create a filing.
registrations|Registrations|Record descriptive registration types only. Omit private identifiers.
timezone|Time zone|Reference zone for this company. Audit timestamps are shown in UTC.
control|Account role|General accepts manual lines. Bank or cash is an asset and credit card is a liability.
contact|Customer or supplier|Select the correct trading party. Add a missing one under Contacts before creating a document.
address|Postal address|Contact mailing details for documents. Include city and postal code.
due|Due date|Date payment is expected. Aging uses the due date and report cutoff.
tax|Tax treatment|Choose an approved effective rule or a supported classification. Check the source evidence before posting.
evidence|Tax evidence|Document why this treatment applies with a certificate reference, supply facts or review note.
recover|Tax recovery|Only check after verifying full eligibility on a qualifying Canadian purchase. Check the preview for any nonrecoverable amount.
version|Rule version|Distinct revision label that identifies a reviewed tax schedule.
scope|Tax scope|Describe sourcing, precise locality and type of supply to which a rule applies.
source|Official source|Complete HTTPS address of the authority material used for the rule.
verified|Verification|On a tax rule, enter the date checked. On payroll, confirm independent review of the amounts before preview.
taxType|Tax component|Choose the applicable levy. Components share the same before-tax base.
pct|Percentage rate|Enter a percent as a number. A hypothetical 6.25 percent would be entered as 6.25.
area|Place of supply|Filter candidate rate windows using the confirmed region. Review dates and current sources.
recovery|Input tax applied|Amount of previously recorded input tax offsetting this remittance. Check the control account.
sku|Stock keeping unit|Stable item code. Use the identical SKU on stock receipts and issues.
units|Units|Positive whole item count. For stock receipts enter the total cost separately.
residual|Residual value|Expected end value. The depreciable amount is cost less residual.
months|Useful life|Number of months for straight-line book depreciation, up to 600.
interest|Interest paid|Interest portion only. Enter principal separately and compare their sum with the bank withdrawal.
ending|Signed ending balance|Closing balance on the statement. Check the ledger sign convention, particularly for credit cards.
row|Statement match|Choose the ledger line with the same amount, date and reference evidence. Each line can clear once.
csv|CSV contents|Use the supplied column names and order, ISO dates and a decimal point. Preview rows before importing.
csvFile|Choose CSV|Select a UTF-8 CSV up to 500 KB. Loading fills the editable text area. Review before importing.
journal|Journal reference|Posted entry associated with the evidence. Open the journal to check the date and amounts.
file|Attachment|Use a trusted PDF, PNG or JPEG up to 4 MiB. Reuse a filename on the same record to add a version.
owner|Assigned to|Person responsible for a task. This text does not send a notification or grant access.
note|Note|Add useful context for the next reviewer. State what was checked and explain exceptions.
notes|Profile notes|Short contact or workplace information. Longer dated notes belong in Files & notes.
role|Company role|Viewer reads. Bookkeeper can post. Reviewer can also review. Employee access is a separate owner decision.
user|Member|Existing login to receive the access change for this business only.
password|Passphrase|Use a unique passphrase of at least 12 characters. A local account has no email recovery.
repeat|Confirm passphrase|Repeat the passphrase exactly, including spaces and punctuation.
new|New passphrase|A replacement of at least 12 characters. Sign in again after saving.
otp|Authenticator code|Use the current six-digit code from the registered authenticator. Check device time if it fails.
secret|Authenticator setup key|Enter this private setup key in your authenticator. Protect the recovery copy and do not share it.
scenario|Practice scenario|Choose a fictional business and industry. A new separate company is created.
other|Other company|Choose a second eligible non-practice business that you own in the same functional currency.
confirm|Confirmation text|Read the consequences, then type the exact uppercase word requested if you intend to proceed.
reason|Reason for reversal|Explain the correction and cite supporting documentation. This text remains in history.
person|Contact person|Individual who handles invoices or payments for a customer or vendor.
terms|Payment terms|Terms for reference, such as net 30. Set the agreed due date on each document.
reference|Trading partner number|Customer or vendor account identifier used in correspondence.
website|Website|Contact web address for reference. Verify it independently.
taxNote|Contact tax reference|Use a description or supporting document reference. Verify the treatment on each transaction.
fromBank|From account|Source of the outgoing bank transfer or card payment. Includes any bank fee.
toBank|Destination account|Receiving bank or card being paid down. Must differ from the source.
fee|Bank fee|Separate verified fee added to the amount debited from the source bank.
feeCode|Fee account|Select the expense account used for the transfer fee.
item|Item description|Describe the good or service for this document line.
qty|Quantity|Number of units, for example 2.50 hours. Enter up to two decimal places.
price|Unit price|Price of one item before tax in document currency.
discount|Line discount|Percentage off this line before tax. Enter 10 for a ten percent reduction.
expires|Valid until|Last day for this offer or expected receipt. Review dates before converting.
`.trim().split('\n').map(line=>line.split('|'))
const parts={CPP:'Canada Pension Plan',QPP:'Québec Pension Plan',QPIP:'Québec parental insurance',EI:'Employment insurance',Federal:'Federal income tax',Provincial:'Provincial income tax',State:'State withholding',Local:'Local withholding',Benefits:'Benefit deductions',FUTA:'Federal unemployment',SUTA:'State unemployment',Other:'Other verified payroll component'}
export function fieldList(){
 return [...fields,...['employee','employer'].flatMap(k=>(S.data?.[k]||[]).map(x=>[k+'_'+x,(k==='employee'?'Deduction':'Employer contribution')+' · '+x,(parts[x]||x)+'. Enter the verified currency amount for this period. '+(k==='employee'?'Reduces take-home pay.':'Adds employer expense without reducing take-home pay.')]))]
}
export const pages=[
 ['Overview','dashboard home cash due work list balances'],['Sales','receivables ar customer invoices receipts overdue sales quotes estimates'],['Purchases','accounts payable ap vendors supplier bills expense purchase orders'],['Contacts','clients suppliers address book vendors'],
 ['Employees','staff directory hr people workers personnel team hire profile emergency info'],['Payroll','pay employees paycheque paycheck salaries wages pay stubs deductions remittance'],['Banking','bank reconciliation match statement cash credit card transactions'],['Accounting','journal ledger bookkeeping audit trail chart accounts coa'],['Reports','financial statements analytics export csv spreadsheet income expense'],['Tax centre','tax center gst hst qst pst sales tax use tax canada us cra irs'],['Operations','inventory stock assets equipment loans borrowing budget planning'],['Review','tasks checklist assistant period close anomalies'],['Documents','file attachments evidence receipts scans'],['Practice','lessons classroom training sample demonstration learn'],['Settings','users access rights business profile preferences timezone language password security'],['Help','support guides definitions how to learning glossary shortcuts troubleshoot']]


// id, section, title, opening action, keywords, steps, worked example, troubleshooting.
const topics=`
practice|Start here|Try a practice business|practice|sample demo tutorial learning training|Choose a scenario. / Open Employees and try the sample timesheet. / Open Sales and inspect an invoice, then follow its journal link.|New practice companies start with Jamie and Morgan. Your existing books stay as they were.|If an older company has no sample employees, create a new practice company. Reset archives the selected practice history.
create|Start here|Set up separate company books|create|setup client new business entity|Choose country and region first. / Check functional currency and start month. / Enter business details and save, then inspect the chart of accounts.|A July fiscal start means the next June closes the year.|Currency and country are fixed. Verify the company name before entering balances.
switch|Start here|Switch companies or clients|switch|practice live separate sign in|Select the business at the top left. / Inspect its name and currency. / Choose another authorized company to change the workspace.|Switch from a practice studio to a second fictional client and check the empty ledger.|Search reads the active business. Switch before looking for records in another one.
find|Start here|Find anything in this company|search|keyboard shortcut locate search bar ctrl k|Press Ctrl+K or / outside a form. / Type part of a name, amount, date or action. / Narrow by category and use arrows and Enter to open the match.|Try Jamie Chen, 7.50, INV-1041, pay stub or balance sheet.|Records span all dates. Report figures use the current period. File contents, passwords and private ID endings are excluded.
keys|Start here|Keyboard and accessibility|go~Help|F1 shortcuts tab escape print|Press Tab or Shift+Tab to move between controls. / Alt+J opens a journal when you can post. / Use F1 inside a form to read field guidance.|Use Ctrl+K, type ledger, then press Enter.|Escape closes a dialog and discards unsaved input. Use Back on previews to edit.
range|Start here|Change dates and currency display|period|month fiscal year quarter filter locale french|Use the period button above reports or sales. / Select a preset or enter both inclusive dates. / Use Settings for Canadian or US date and number formatting.|Use 1 January through 31 March for a calendar first quarter.|The fiscal preset uses the business start month. A locale change does not convert the ledger.
portable|Start here|Back up, restore and upgrade a USB copy|go~Settings|backup recovery save copy lost restore usb flash portable windows install|Use Back up & exit in the desktop controller and wait for shutdown. / Keep a second copy on another drive. / To restore into a fresh extraction, copy the verified database into Books as Alder.sqlite3 before the first launch.|Keep the original folder intact while testing a copy under a new folder name. Sign in using the original account.|Never replace a running database or copy only the EXE. Exit fully before ejecting. Windows may block portable programs.
employee|People & pay|Add an employee and find their information|employee|new hire records personnel profile staff address phone emergency HR SIN SSN TD1 W4|Choose Employees then Add employee. / Enter identity, job and pay terms. Expand Contact, Workplace, Leave and Payroll records. / Save, then open the name to view the six file tabs.|Try number EMP-003, hourly pay 24.50 and a 36.75 overtime rate. Set an opening vacation balance of 16 hours.|Employee number stays fixed. Use only fictional details and the last four digits in reference fields. No directory access means the owner needs to grant permission.
edit|People & pay|Change pay, employment or termination details|go~Employees|raise compensation inactive offboard final pay promotion staff status|Open the employee name and choose Edit profile. / Record a reason and revise the terms. / Open Changes to inspect earlier versions.|For final pay enter the last working day and keep the final period within the service dates.|Changes apply to subsequent calculations. Finish old-rate pay before changing a rate. A split-rate period needs a reviewed adjustment.
hours|People & pay|Record a timesheet|hours|time card timesheet shifts hours vacation overtime sick|Choose an employee and work day. / Separate regular time, overtime and leave. / Submit for approval and open Timesheets.|For a 7 hour 30 minute day enter 7.50 regular hours.|One live record per employee and day. The total cannot exceed 24 hours. A posted period blocks new time.
timeDecision|People & pay|Approve or reject hours|section~Employees/Timesheets|review pending time timesheet missing|Filter to Pending. / Choose Review and check the day, person and hour types. / Approve correct time or reject an incorrect row with a reason.|Reject an incorrect six-hour entry, then record the corrected seven-hour day.|Use Withdraw on approved unpaid hours, explain the correction, then re-enter the day. Paid time requires a payroll correction first. Pending time blocks payroll.
leave|People & pay|Check vacation and sick balances|section~Employees/Leave balances|pto entitlement leave accrual absence bank holiday|Enter opening hours at setup. / Review hours earned in the pay run. / For a manual correction select Adjust hours and enter the signed change and reason.|Opening 16 plus 3 accrued less 8 taken leaves 11 hours.|Taking leave changes the balance at payroll posting. A manual adjustment changes it immediately. Avoid recording it twice.
personnelFile|People & pay|Attach personnel documents|personnelFile|employee files attachments version scan contract onboarding|Select a person and a category. / Choose a trusted fictional PDF or image. / Open the employee file and select Files & notes.|Upload a revised sample agreement with the same name to retain both versions.|Personnel files require employee permission. Avoid sensitive originals. This portable database is unencrypted.
staffNote|People & pay|Add a dated employee note|staffNote|memo personnel reminder training review|Choose a person, date and subject. / Type the note and save. / Search by subject to return to it.|Use a subject like Training completed and record the relevant course.|Notes are historical. Add a follow-up note to clarify an earlier one.
payRun|People & pay|Run payroll and check take-home pay|payRun|salary pay employees cheque paycheck paycheque gross net pay deductions cpp qpp ei federal state tax medicare fica|Review time and employment dates. / Choose the work period, pay date, bank and employees. / Enter verified deductions and employer contributions. Confirm verification and compare the preview with the approved register. / Post once and open a pay stub.|Eight regular hours at 25 plus one overtime hour at 37.50 gives 237.50 gross. A verified deduction of 25 leaves 212.50 net. Employer costs are separate.|No statutory withholding calculation, automatic proration, filing or transfer. Blank components mean zero. A full salary period pays annual salary divided by the schedule.
stub|People & pay|Print a pay stub and check year to date|section~Payroll/Pay stubs|payslip paystub pay statements YTD earnings T4 W2|Open Payroll then Pay stubs. / Select the statement and compare gross, employee deductions, employer amounts and net. / Use Print / PDF and check the destination.|A 52,000 annual salary on a biweekly cycle produces 2,000 base per full period.|YTD uses pay dates and dated reversals for individual runs only. Group journals are separate. This is not a T4, W-2 or filing service.
cancelRun|People & pay|Reverse a payroll mistake|section~Payroll/Pay runs|cancel void correction overpayment|Open the latest pay run reference. / An authorized reviewer or owner enters a reason and reversal date. / Review the opposite journal and confirm the reopened hours.|A reversal restores used leave and removes that run’s accrued hours.|A later run or remittance, bank match, lock or negative leave balance can block reversal. Arrange payment corrections separately.
payroll|People & pay|Enter a group payroll journal|op~payroll|external register bulk total deduction|Choose a reference and date. / Copy gross, deductions and employer contributions from a verified external register. / Confirm the payment account and preview.|Gross 1,000 less 200 withheld gives 800 paid. Employer contributions increase the amount owed separately.|A group entry has no individual statements. Avoid entering the same wages here and in Run payroll.
remit|People & pay|Record a payroll remittance|op~remit|payroll remittance payable liability CRA IRS|Compare the component report and outstanding payroll liability. / Enter a completed remittance date, reference, payment account and amount. / Check the debit to payroll payable.|An actual 275 payment reduces the outstanding liability and bank by 275.|Payments cannot exceed the recorded liability. Reconcile each authority externally.
access|People & pay|Grant employee and payroll access|go~Settings|staff permission bookkeeper denied grant privacy|The owner opens Settings and Company access. / Give an existing member a Bookkeeper or Reviewer role. / Choose Grant access and confirm the scope.|A reviewer can inspect the ledger without seeing individual files until granted permission.|Role changes remove employee permission. General ledger amounts remain visible. Close open views on shared PCs.
order|Buying & selling|Prepare a quote|newOrder~Quote|quotation estimate conversion proposal|Open Sales and select Quote. / Add the customer, reference, expiry and before-tax items. / Save and print the quote. / Once agreed, open the quote reference and convert it to an invoice.|Two hours at 50 less 10 percent totals 90 before tax.|Expired quotes cannot be converted. Cancel and replace an order if the agreed items changed.
so|Buying & selling|Create a sales order|newOrder~Sales order|customer order fulfillment delivery|Select Sales order under Sales. / Choose the customer, expected date and lines. / Convert the whole order to an invoice when appropriate.|An order for three goods can use a single quantity of 3.|Orders do not reserve inventory. Enter inventory costs separately.
po|Buying & selling|Create a purchase order|newOrder~Purchase order|supplier vendor purchase PO quote estimate|Open Purchases and choose Purchase order. / Enter the supplier, reference, delivery date and line items. / Save, then convert to a bill when the supplier invoices you.|A purchase order for two items at 10 totals 20 before tax.|Each order converts once. Check tax and rates at conversion. For an amended order cancel and replace it.
items|Buying & selling|Itemize a document|go~Sales|unit price quantities discount line items multiple accounts bill services|Begin an invoice, bill or paid expense. / Choose Use line items and add descriptions, accounts, quantities and prices. / Check the subtotal and review before posting.|A quantity of 2.50 at 30 less 10 percent produces 67.50 before tax.|Use one document currency and one tax treatment per document. Each line rounds to cents before aggregation. Split items with different tax treatment across documents.
editContact|Buying & selling|Update a contact|go~Contacts|edit customer change vendor billing address phone|Select a contact and Edit contact. / Give a reason, check all details and save. / Use Contact changes to inspect earlier updates.|Change the mailing address before issuing the next invoice.|The display name identifies historical transactions. A new address affects new documents only.
transfer|Ledger & bank|Move funds or pay a credit card|transfer|transfer between banks pay visa mastercard bank fee|Select the paying bank and a different receiving bank or card. / Enter the transfer and a separate bank fee if applicable. / Review the journal and reconcile each statement independently.|A transfer of 200 with a 2.75 fee withdraws 202.75 and credits the receiving bank statement by 200.|This records a completed payment. It does not initiate one. Enter the underlying card expense separately.
contact|Buying & selling|Add a customer|contact~Customer|client contact party email address|Open Contacts. / Add the customer name and contact details. / Use the customer on an invoice or open the statement.|Enter a recognizable display name and postal address.|A supplier is separate. A business acting in both roles needs both records.
supplier|Buying & selling|Add a supplier|contact~Supplier|vendor contact creditor|Open Contacts and choose Supplier. / Enter the display name, address and phone. / Select that supplier for a bill or paid expense.|Use the legal vendor name printed on the bill.|Search existing contacts before adding a near duplicate.
issue|Buying & selling|Create a sales invoice|issue~Invoice|customer accounts receivable sell revenue ar invoice|Choose a customer and unique reference. / Enter issue and due dates, revenue account and before-tax amount. / Confirm tax evidence and review the journal. / Post and open the reference to print.|A 500 invoice with no tax debits receivables 500 and credits revenue 500.|If a customer is missing, add a customer first. Use an approved rule covering the document date.
bill|Buying & selling|Record a supplier bill|issue~Bill|vendor purchase accounts payable ap outstanding|Select the supplier. / Enter the supplier invoice reference and due date. / Assign expense and tax treatment. / Review, post and pay it when settled.|An unpaid 100 office supply bill adds 100 to expenses and payables before any tax.|Use Paid expense for an already paid purchase to avoid duplicating a liability.
expense|Buying & selling|Record a paid expense|issue~Expense|receipt card cash petty cash purchase|Choose the supplier and bank, cash or card. / Enter the net cost, category and tax evidence. / Post and attach the receipt to the journal.|For a 30 card purchase, check that the card liability increases by 30 before tax.|Keep personal purchases separate and check for a previously entered bill.
settle|Buying & selling|Receive or make partial payments|go~Sales|settle deposit collection customer receipt pay bill part payment|Open an invoice or bill with an outstanding balance. / Choose Receive payment or Record payment. / Enter a payment reference and the actual amount paid. / Preview the bank and control lines.|Receive 40 against an invoice for 100 to leave 60 open.|Check the date and latest activity. Amounts cannot exceed the balance. No transfer is sent.
credit|Buying & selling|Credit an unpaid document|go~Sales|refund cancel full credit note void|Open an unpaid invoice or bill. / Select Full credit. / Supply a credit reference and reason. / Review the reversal and original link.|A full credit for an unpaid 75 bill removes all 75 from payables.|Only completely unpaid documents qualify. Resolve partial returns and paid items with a reviewer.
statement|Buying & selling|Read a contact statement|go~Contacts|party balances collections owing aging|Open Contacts. / Select Statement beside the party. / Check the cutoff and original currency. / Use Change period to check opening and closing balances, then print the statement.|Compare the remaining amount with Receivables aging or Payables aging.|Statements include invoices, bills and linked payments or credits. Fully paid direct expenses are excluded.
foreign|Buying & selling|Enter a foreign invoice or payment|go~Sales|currency fx exchange gains losses cross border usd cad|Choose document currency. / Enter functional currency per foreign unit and record the dated source. / Enter the payment rate again at settlement.|A 100 foreign unit invoice at 1.35 carries at 135. Collecting at 1.36 produces a one-unit gain.|Confirm the direction of the rate and evaluate taxes and any required revaluation separately.
account|Ledger & bank|Add a chart of accounts code|account|chart accounts coa bank card petty cash|Open Accounting then Account. / Choose a unique number, name and class. / Choose the role and save.|Petty cash normally uses an asset with a bank or cash role.|Controlled accounts require dedicated workflows. Check the class if the expected bank option is missing.
savePlan|Ledger & bank|Save a draft or recurring entry|section~Accounting/Drafts & recurring|schedule template repeat monthly bills invoices journal|Prepare a new journal, bill, invoice or expense and choose Review. / Select the Save draft button before posting. / Choose a name, frequency and optional last date. / Open Accounting then Drafts & recurring.|A monthly schedule starting 31 January uses the last day in February and returns to 31 March.|This stores fixed reviewed inputs. No background posting. Opening journals can only be saved once. Order conversions are excluded.
postPlan|Ledger & bank|Review and post a scheduled entry|section~Accounting/Drafts & recurring|approve stop skip schedule occurrence recurring automatic draft|Open the schedule and inspect the next date, amounts and terms. / For a document enter a unique reference. / Review and confirm the entry. Skip or stop with a reason if needed.|A bill originally due 15 days after issue will keep the 15-day interval.|Terms are fixed. Check the tax rule and currency rate each time. Stop and replace outdated schedules. Use Skip date to move past a locked period.
journal|Ledger & bank|Post a balanced journal|journal|debit credit dr cr manual adjusting entry opening ledger|Choose the entry type and date. / Enter the description and at least two lines. / Put one positive amount on each line’s appropriate side. / Review the zero difference before posting.|For a fictional 100 founder deposit debit bank 100 and credit owner equity 100.|A balanced journal can still use the wrong accounts. Use Sales, Purchases or Payroll for controlled balances.
opening|Ledger & bank|Bring forward opening balances|journal|migration setup initial starting balance|Reconcile the prior closing trial balance. / Select Opening and enter eligible account balances at cutover. / Recreate open items in their source workflows. / Compare the resulting trial balance.|Start with an isolated practice ledger and a matching bank and equity pair.|Avoid counting both a control total and its detailed documents. Plan complex migrations separately.
reverse|Ledger & bank|Correct a posted journal|go~Accounting|undo error edit delete reversal|Open the original journal. / Select Reverse when available. / Choose an open date and explain why. / Review and post the corrected entry separately.|Reverse an office expense posted to rent and enter it under supplies.|Entries are permanent. Controlled workflows can require a credit or payroll reversal.
journalPreview|Ledger & bank|Import journal lines from CSV|journalPreview|bulk journal migration import spreadsheet|Choose a CSV or paste rows with the supplied header. / Repeat reference, date, kind and description on every line of a group. / Review duplicates, balance and post.|Use the bundled opening example for two sides of one entry.|Do not use thousands separators. A missing account or unbalanced group blocks posting.
preview|Ledger & bank|Import a bank statement|import|csv upload bank credit card transactions|Choose a bank or card. / Load a CSV using date, description, amount and reference columns. / Preview skipped duplicates and confirm import.|A withdrawal can be 2026-03-01,Rent,-900.00,R1.|Importing statement rows does not post expenses. Record missing ledger entries separately.
reconcile|Ledger & bank|Reconcile a bank or credit card|go~Banking|match bank statement difference balance uncleared|Choose the account and check the previous close. / Match each cleared statement row to its ledger line. / Enter the statement end date and signed closing balance. / Reconcile when the movement agrees.|Opening 200 plus a deposit of 50 less a payment of 30 closes at 220.|The first reconciliation starts at zero. Check fees, duplicates, outstanding cheques and card signs.
`

+`
rule|Tax & controls|Propose a dated tax rule|rule|GST HST PST QST sales use tax rate jurisdiction|Check a current official source and supply facts. / Enter region, scope, effective dates, source and verification date. / Add applicable components and propose a version.|For a fictional training rate of 5 percent on 100 the exclusive tax would be 5.|An approved version is needed before posting. Components share one exclusive base. Unsupported bases require separate review.
approve|Tax & controls|Inspect or approve a rule|go~Tax centre|rate missing effective date tax verification|Open Tax centre and inspect a pending version. / Review dates, registration, scope, source and each component. / An authorized reviewer confirms approval.|Check that the supply date actually falls in the approved window.|Approval is final. Create another version for a change. An expired window cannot cover a later sale.
candidates|Tax & controls|Use the Canadian reference windows|candidates|CRA canada GST HST QST PST input tax credit ITC|Select the confirmed place of supply. / Compare the candidate with a current authority source. / Enter the applicable scope and review the proposal.|A business address and the place of supply may differ. Inspect both before proceeding.|Offline examples can age. They do not cover every tax, exemption or locality. No rule is activated automatically.
us|Tax & controls|Review US state and local taxes|go~Tax centre|United States nexus certificate sales use tax IRS|Determine relevant state and local jurisdiction externally. / Confirm sourcing, nexus, exemption evidence and product taxability. / Record the approved components and check the working paper.|Record the certificate reference in evidence when the reviewed treatment requires it.|A currency selection does not determine tax. Combined and special bases need separate review.
taxpayment|Tax & controls|Record tax paid|taxpayment|remit remittance sales tax GST HST input|Reconcile tax by authority to tax controls and the filing. / Supply the actual payment and any supported recovery. / Confirm the bank and tax balances before posting.|Compare the posted cash amount to the payment confirmation.|No returns are filed. Keep different authorities and periods separate in your supporting records.
receive|Operations|Receive inventory|op~receive|buy stock items quantity warehouse SKU|Choose Receive stock. / Enter the SKU, count and total landed cost. / Check the bank payment and inventory debit.|Ten units at a combined cost of 120 add 10 units worth 120.|Use total cost here. Enter stock movements in date order.
consume|Operations|Issue stock and record cost of sales|op~consume|sell inventory COGS weighted moving average|Enter the same SKU and number issued. / Inspect the moving-average cost and post. / Record customer revenue separately.|Issuing three of ten units worth 120 in total moves 36 to cost of sales.|Stock cannot go below zero. An invoice alone does not relieve inventory.
asset|Operations|Buy fixed equipment|op~asset|asset capital cost purchase residual|Enter the asset reference, acquisition date and capitalized cost. / Specify residual value and useful life. / Inspect the bank and fixed asset lines.|A 1,300 asset with residual 100 has 1,200 of depreciable cost.|This workflow records a cash purchase. Check capitalization policy separately.
depreciate|Operations|Post monthly depreciation|op~depreciate|asset straight line accumulated depreciation CCA|Choose an asset and the next unposted month. / Inspect the charge. / Post once and compare the asset register.|Cost 1,300 less 100 residual over 12 months yields 100 per month.|Start with the acquisition month. Book depreciation is separate from tax allowances.
borrow|Operations|Record loan proceeds|op~borrow|loan debt finance financing|Enter the lender and loan reference. / Enter the funds received and deposit account. / Check that outstanding principal increases.|Borrowing 8,000 increases both bank and debt by 8,000.|Do not treat borrowed funds as revenue.
repay|Operations|Repay principal and interest|op~repay|loan payment interest split|Choose the original loan. / Enter principal and interest separately using the lender statement. / Verify the full bank withdrawal.|A payment of 320 with 20 interest reduces principal by 300.|Check any loan fees separately. Principal cannot exceed outstanding debt.
budget|Operations|Set or revise a monthly budget|op~budget|forecast plan scenario variance|Use the first day of the month. / Select the account, scenario and matching dimension. / Save and compare Budget vs actual.|For a revised target reuse the same month, scenario, account and tag with a new reference.|A different spelling creates another reporting group. Budgets do not post ledger entries.
advance|Operations|Record an intercompany advance|advance|related party loan transfer between companies|Own both non-practice businesses in one currency. / Pick the second business and enter amount, purpose and reference. / Check both journals before posting.|An advance reduces cash in one company and increases it in the other.|Review legal terms and tax consequences separately. Check both companies for locked dates.
combine|Operations|Compare two trial balances|combine|combined companies elimination consolidation|Select an eligible second business. / Choose the cutoff. / Review both trial balances and matched eliminations before printing.|A matching advance can remove a pair of reciprocal balances.|Only matched advances are eliminated. Full consolidation and ownership adjustments need separate work.
task|Review & reports|Assign a follow-up task|task|todo due checklist reminder complete|Open Review and choose Add task. / State the next action, owner and due date. / Use Complete with a note once resolved.|Ask the bookkeeper to investigate an unmatched cheque by Friday.|A task is local. It does not email the assignee.
review|Review & reports|Review journals and exceptions|go~Review|assistant anomalies duplicate receipts control differences|Open Review and inspect control differences. / Choose Local assistant. / Follow a journal link to its evidence and have a different authorized person record the review.|Two matching supplier bills on the same day may be duplicates or separate purchases.|Do not reverse automatically. Suggestions are checks on available records, with no external service.
upload|Review & reports|Attach receipts and statements|upload|files evidence upload document version PDF|Open the journal or Documents. / Select category and a trusted file. / Open the journal again to verify its file list.|A second receipt.pdf on the same journal becomes version 2.|Choose a simple filename and PDF, PNG or JPEG up to 4 MiB. Ordinary attachments are visible to company users.
workbook|Review & reports|Export an Excel workbook|workbook|export spreadsheet XLSX multiple reports combined excel download|Open Reports and choose the period. / Select Excel and choose the selected report or all available reports. / Check the company and dates shown on each sheet.|Export all reports at month-end for a local review copy. The first four rows stay visible while scrolling.|Excel export includes all rows for the period before text and account filtering. Use CSV for the filtered screen. Protect payroll exports.
reports|Review & reports|Read, filter and export a report|go~Reports|print pdf csv excel spreadsheet download columns sort|Pick a report and date range. / Choose a column to sort or type a filter. / Follow blue references to source entries. / Export visible rows or use Print / PDF.|Filter a ledger to a project and compare its lines with Project & department.|A text filter hides rows. Totals already in the report still cover the full calculation. Clear filters for a complete export.
savedReports|Review & reports|Save a report view|go~Reports|favorite preset bookmark filters|Choose the report, dates and filters. / Open Views and save the current view. / Select the saved description to restore it.|Save a bank ledger view and a trial balance view for the same month.|Views last for this browser tab and company. Closing the tab or signing out can remove them.
audit|Review & reports|Trace who changed a record|section~Accounting/Audit trail|history audit trail author actor timestamps|Open Accounting and choose Audit trail. / Filter by login, action or reference. / Compare the UTC timestamp with the source journal or record.|Look up the actor for a new invoice and compare the journal author.|Audit time may differ from the local posting date. Employee history needs employee permission.
lock|Review & reports|Finish a month and lock dates|lock|month end period closing close books freeze unlock|Reconcile bank, receivables, payables, taxes and payroll. / Inspect accruals, missing documents, depreciation and reviews. / Save a backup. The owner confirms a permanent cutoff.|A lock through 31 March blocks posting in March or earlier.|Check every adjustment before confirming. This ledger has no unlock operation.
yearclose|Review & reports|Close a fiscal year|yearclose|year end annual retained earnings|Verify year-end adjustments and the company fiscal month. / Back up and review the final reports. / Preview the closing journal and confirm only when ready.|A January start uses a December year-end. Check the transfer of net income to retained earnings.|Closing locks those dates permanently. Investigate differences before closing.
member|Access & support|Manage business users and roles|member|staff permissions viewer bookkeeper reviewer login invite|The owner selects Manage in Settings. / Enter a login and business role. / Set an initial passphrase for a new user. / Grant employee access separately if required.|A viewer can read reports while a bookkeeper can post.|Practice books are single-owner workspaces. Removing a role does not erase history.
password|Access & support|Change your passphrase|password|password reset sign in account security|Enter the current passphrase. / Save a unique replacement. / Sign back in.|Store recovery information away from the USB drive.|No email reset is available. Backups still use the credentials that existed when they were made.
mfa|Access & support|Set up an authenticator|mfa|2fa MFA two factor login OTP security|Add the displayed key to a time-based authenticator. / Protect a recovery copy. / Enter the current six-digit code and sign in again.|Use a fresh code if the current one is about to expire.|Check device time. Losing the key and authenticator can prevent access.
reset|Access & support|Restart a practice scenario|reset|archive reset start over|Confirm that the selected business is practice. / Keep a separate backup if you want the old exercises. / Type the confirmation word to archive it and open a fresh copy.|Create a new practice company instead when you want to keep both accessible.|Reset also archives lesson attempts in that practice book.
blocked|Access & support|Resolve a missing button or failed save|go~Settings|permission rejected error denied locked stale failed duplicate|Check company, role and active date filters. / Read the error and check the source record. / If another user posted first, reload the view and verify the new values.|An old preview is blocked after a source changes. Review it again before posting.|Do not submit a duplicate after a lost connection. Reopen the ledger and search for the reference first.
privacy|Access & support|Protect the portable copy|go~Settings|security privacy offline open source licence agpl|Treat the entire drive and backups as confidential. / Use fictional data in this evaluation build. / Sign out and use Back up & exit before leaving a computer.|Alder Bookkeeping 0.2 includes its source and notices under AGPL-3.0-or-later.|The local database and attachments are unencrypted. The app cannot control downloaded copies or traces on the host PC.
`
export const guides=topics.trim().split('\n').filter(Boolean).map(line=>{const [id,group,title,route,keywords,steps,example,check]=line.split('|');return {id,group,title,route,keywords,steps:steps.split(' / '),example,check}})
const reportNotes={
 'Trial balance':'Compare cumulative debit and credit balances by account. Equal totals do not guarantee correct coding.',
 'Income statement':'Compare revenue, expenses and net results for the period. Also called profit and loss or P&L.',
 'Balance sheet':'Check assets against liabilities plus equity at the cutoff, including earnings.',
 'Cash movement':'Reconcile opening cash, changes and closing cash by account.',
 'General ledger':'Inspect activity and balances for a code. Open a journal reference to see the other side.',
 'Journal register':'Find the author and totals of each posted entry.',
 'Project & department':'Compare revenue, cost and margin by dimension. A blank tag is unassigned.',
 'Monthly results':'Follow changes in income and expenses from month to month.',
 'Cost of goods sold':'Review posted inventory costs alongside separate sales revenue.',
 'Receivables aging':'Find customers owing money and group unpaid invoices by lateness. Also known as aged debtors or AR.',
 'Payables aging':'Check vendor balances and upcoming bills by due date. Also known as aged creditors or AP.',
 'Party statements':'Review amounts issued, settled and still outstanding in document currency.',
 'Tax working paper':'Review document treatment, taxable amounts and recoveries before preparing a return elsewhere.',
 'Tax by authority':'Trace each tax component to its rule and authority. A document base can occur on multiple rows.',
 'Tax controls':'Compare the tax ledger balances with remittances and supporting evidence.',
 'Bank reconciliation':'Look up completed statement balances and cleared movements.',
 'Cash flow analysis':'Review cash movements by posting type, including receipts and payments.',
 'Cash forecast':'Estimate near-term cash from open documents. This is a projection.',
 'Budget vs actual':'Match each planned scenario to activity on its account, month and dimension.',
 'Inventory valuation':'Inspect remaining quantity and carrying cost by SKU.',
 'Fixed asset register':'Compare acquisition cost, residual value and accumulated depreciation.',
 'Depreciation':'Review each monthly book charge back to its posted journal.',
 'Loan balances':'Check original financing, recorded interest and remaining principal.',
 'Payroll register':'Inspect total payroll by reference, including group-only journals and reversals.',
 'Payroll components':'Check each employee deduction or employer expense by component.',
 'Customer aging summary':'See which customers owe the most in each overdue range. Check original currencies before combining figures.',
 'Supplier aging summary':'Prepare a payment list by currency and the number of days since each vendor due date.',
 'Sales by customer':'Compare before-tax and gross sales by customer and invoice currency, net of credits.',
 'Purchases by supplier':'Review net purchases from bills and paid expenses, including dated corrections.',
 'Document lines':'Check item quantities, unit prices, discounts and account allocation on trade documents.',
 'Open quotes and orders':'Track outstanding proposals, customer commitments and supplier orders before conversion.',
 'Receipts and payments':'Reconcile customer and supplier settlements, bank movements and exchange gains.',
 'Bank transfers':'Check bank moves, card payments, fees and reversal status against the receiving statement.',
 'Employee roster':'Check jobs, departments, service dates, frequency and employment status.',
 'Employee pay breakdown':'Compare base pay to leave, overtime, additions and signed adjustments.',
 'Deductions by employee':'Look up one deduction or employer contribution across verified individual pay runs.',
 'Leave activity':'Trace earned, used and manually adjusted hours by employee and leave type.',
 'Employee earnings':'Compare earnings, deductions and net pay for each employee statement.',
 'Employee year to date':'Compare calendar YTD employee pay through the report end date.',
 'Timesheets':'Inspect daily hours and current approval status.',
 'Leave balances':'Review current vacation and sick hours before accepting leave.'
}
export function topicsForBook(){
 return [...guides,...Object.entries(S.data.reports).map(([name,r])=>({id:'report-'+name,group:'Report index',title:name,route:'report~'+name,keywords:r.columns.join(' '),steps:[reportNotes[name]||r.note,'Check the company and report dates. Open linked accounts and journal references to inspect the underlying entries.'],example:'Columns · '+r.columns.join(' · '),check:r.note||'Clear any text filters and check the cutoff before relying on totals.'}))]
}
export function allowed(g){
 const a=g.route.split('~')[0]
 if(['go','section','switch','report','workbook','period','practice','search','create','password'].includes(a))return true
 if(a==='mfa')return !S.session.user.protected
 if(!can())return false
 if(g.group==='People & pay'&&!S.data.staffAccess)return false
 if(['lock','yearclose','member','advance','combine','reset'].includes(a)&&!owner())return false
 if(['member','advance','combine'].includes(a)&&S.data.book.practice||a==='reset'&&!S.data.book.practice)return false
 if(['rule','candidates','taxpayment'].includes(a)&&!senior()||a==='candidates'&&!S.data.caReference)return false
 if(['hours','personnelFile','staffNote'].includes(a)&&!S.data.staff.length||a==='upload'&&!S.data.lines.length)return false
 return true
}

