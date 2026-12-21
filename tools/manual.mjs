import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {S,h} from '../App/web/ui.js'
import {helpIndex} from '../App/web/help.js'
import {guides} from '../App/web/reference.js'
const x=JSON.parse(readFileSync(0,'utf8'))
const get=country=>{S.data={reports:x.reports,employee:x.employee[country],employer:x.employer[country]};return helpIndex()}
const ca=get('CA'),us=get('US')
const items=[...new Map([...ca,...us].map(x=>[x.id,x])).values()]
const groups=[...new Set(items.map(x=>x.group))]
const content=groups.map((k,i)=>{
 const list=items.filter(x=>x.group===k)
 return `<section id="part${i}"><header><small>${String(i+1).padStart(2,'0')} &nbsp; / &nbsp; ${list.length} entries</small><h2>${h(k)}</h2></header>${list.map(g=>`<article data-keys="${h([g.group,g.keywords].join(' '))}" id="${h(g.id.replaceAll(' ','_'))}"><h3>${h(g.title)}</h3>${g.steps.length===1?'<p>'+h(g.steps[0])+'</p>':'<ol>'+g.steps.map(s=>'<li>'+h(s)+'</li>').join('')+'</ol>'}${g.example?'<p class="eg">'+(k==='Report index'?'':'<b>Example</b> &nbsp; ')+h(g.example)+'</p>':''}${g.check?'<p class="check"><b>Check</b> &nbsp; '+h(g.check)+'</p>':''}</article>`).join('')}<a class="up" href="#start">Back to contents ↑</a></section>`
}).join('')
const html=`<!doctype html><html lang="en"><head><title>Alder Bookkeeping · Handbook 0.2</title><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{box-sizing:border-box}body{margin:0;font:16px/1.58 "Segoe UI",Arial,sans-serif;color:#192f2a;background:#f6f8f5}h1,h2,h3{line-height:1.2;letter-spacing:-.5px;font-weight:600;margin:0}h1{font-size:clamp(34px,5vw,53px);max-width:22em;margin:15px 0 12px;letter-spacing:-1.8px}h2{font-size:29px;margin:6px 0 18px}h3{font-size:20px}p{margin:9px 0}a{color:#145b4b;text-decoration-thickness:1px;text-underline-offset:3px}small{font-size:12px;letter-spacing:1.25px;font-weight:600;color:#387263}
.hero{background:#103b35;color:white;padding:45px 6vw}.hero>div,.layout{margin:auto;max-width:1120px}.hero p{max-width:680px;color:#deefe9;font-size:17px}.hero small{color:#c4e9a8}.layout{display:grid;grid-template-columns:240px minmax(0,1fr);gap:46px;padding:36px 18px}aside{position:sticky;top:22px;align-self:start;max-height:93vh;overflow:auto}nav{display:grid;gap:8px;margin:17px 0}nav a{text-decoration:none;font-weight:550;font-size:15px}nav a:hover{text-decoration:underline}input,button{background:white;border:1px solid #aecabc;color:#174338;border-radius:9px;padding:11px 14px;font:inherit;width:100%}button{cursor:pointer;background:#e5f0e9;font-size:14px}section{margin-bottom:40px;scroll-margin-top:14px}article,.intro{border-radius:13px;border:1px solid #dce7df;padding:23px 26px;background:white;margin:14px 0;overflow-wrap:anywhere}article{scroll-margin-top:14px}ol{padding-left:21px}li{padding-left:3px;margin:6px 0}.eg,.check{padding:11px 14px;font-size:15px;border-radius:9px}.eg{background:#eef7f0}.check{background:#faf5e7}.up{display:block;text-align:right;font-size:14px}.intro{margin:0 0 32px}.intro h3{margin-top:20px}.intro a{font-weight:550}#count{font-size:14px;color:#52716b}.links{display:flex;flex-wrap:wrap;gap:8px 18px;margin:16px 0}
@media(max-width:750px){aside{position:static;max-height:none}.layout{display:block}.hero{padding:30px 18px}nav{display:flex;flex-wrap:wrap;gap:8px 15px}.intro{margin-top:22px}article,.intro{padding:17px}}
@media print{body{background:white;font-size:10pt}.hero{padding:0;margin-bottom:12pt;color:#103b35;background:white}.hero p,.hero small{color:#103b35}.layout{display:block;padding:0}aside,.up{display:none}article,.intro{break-inside:avoid;padding:10pt;margin:0 0 8pt}header,h2,h3{break-after:avoid}h1{font-size:26pt}h2{font-size:18pt}h3{font-size:13pt}.check,.eg{font-size:10pt;padding:0}.intro{break-after:page}a{color:inherit}section+section{break-before:page}}
</style></head><body id="start"><div class="hero"><div><small>ALDER BOOKKEEPING &nbsp; / &nbsp; PORTABLE 0.5.0 &nbsp; / &nbsp; DECEMBER 2026</small><h1>A bookkeeper’s guide to Alder</h1><p>${guides.length} workflows, ${Object.keys(x.reports).length} report guides and a field reference for Canadian and US practice books. Use this handbook offline.</p></div></div><div class="layout">
<aside><label for="q"><b>Search the handbook</b></label><input id="q" type="search" placeholder="e.g. vacation hours"><p id="count" aria-live="polite">${items.length} entries</p><nav>${groups.map((k,i)=>`<a href="#part${i}">${h(k)}</a>`).join('')}</nav><button onclick="print()">Print visible topics / PDF</button></aside>
<main><div class="intro"><small>FIVE-MINUTE TOUR</small><h2>Try a full pay run</h2>
<p>Extract the entire ZIP to a new, writable folder. Open <b>Alder Books.exe</b> and select a practice company. Each business has its own team, six months of entries and a prepared payday.</p>
<ol><li>On <b>Overview</b>, select <b>Run payroll</b>. Check the dates, paying account, five selected employees, gross pay, deductions and take-home pay.</li>
<li>Open <b>Review pay &amp; deductions</b> for each employee. Compare an hourly worker with a salaried colleague. Follow the paid leave, overtime and the Saturday cheque.</li>
<li>Confirm the inputs, choose <b>Review payroll</b>, check the journal and post once. Open a pay stub. Compare current pay with year-to-date earnings.</li>
<li>On <b>Payroll</b>, review the next submitted shift. After the decision, choose <b>Prepare next payday</b>. This adds a new set of sample hours. A separate confirmation is needed to post pay.</li>
<li>Use <b>Custom run</b> for employees you add yourself. Québec, US and out-of-range practice cases use invented manual registers. For eligible Canadian practice payroll Alder uses the installed tables. No filing or actual payment occurs.</li></ol>
<h3>Work through an ordinary day</h3>
<p>Open <b>Practice</b> and choose an example to start a prefilled entry. The 21 tasks link to real records. Collect a customer payment, apply a supplier payment and complete an unfinished invoice. Try a purchase order, stock receipt, card import, recurring bill and loan instalment.</p>
<p>Use <b>Documents</b> to inspect source copies. Original employment terms are in <b>Employees → Personnel files</b>. Review the five month-end checks separately from current activity. Figures and tax examples are fictional.</p>
<div class="links"><a href="#practicePay">First payday</a><a href="#practiceNext">Another pay period</a><a href="#practiceExamples">Prepared entries</a></div>
<div class="links"><a href="#employee">Employee file</a><a href="#issue">Invoice</a><a href="#reconcile">Bank matching</a><a href="#savePlan">Recurring entries</a><a href="#workbook">Excel export</a></div>
<h3>Try an automatic Canadian paycheque</h3>
<p>In a Canadian CAD practice business, open <b>Overview → CRA Tax Update</b>. Inspect T4127 edition 123. The included tables work offline. To test the review flow without a connection, export the table, choose Import file, select 123 and open that same file. Review the source before confirming.</p>
<ol><li>Add a fictional employee called Taylor Spruce, employee number TEST-4. Choose Alberta as employment region, hire date 1 January 2026, salary 52,000, biweekly, Cheque.</li>
<li>Open <b>Pay &amp; tax → Set up deductions</b>. Use 1 January 2026, 26 pays, standard CPP and EI, blank basic claims and zero earlier amounts. For this example the employee has no earlier payments.</li>
<li>Run payroll for this employee alone. Set 23 June through 6 July 2026, pay date 8 July 2026, reference AUTO-7. Choose Calculate with CRA formulas. Expand components in the preview.</li>
<li>The expected practice figures are 2,000.00 gross, 110.99 CPP, 32.60 EI, 163.23 federal and 78.45 provincial tax, leaving <b>1,614.73</b> net. This example illustrates the included formula and requires independent verification before any live use.</li>
<li>Post the practice run. Open <b>Cheques → Test alignment</b>. Print on plain paper or save a PDF. Select Taylor, assign stock number 1500 and try the print window. Practice output is marked VOID. Mark the sheet printed only after checking it.</li></ol>
<div class="links"><a href="#cra">CRA Tax Update</a><a href="#taxSetup">TD1 and balances</a><a href="#cheques">Print cheques</a><a href="#stockHistory">Replace a cheque</a></div>
<h3>Seven Alberta businesses across six communities</h3><p>Choose Practice company to meet a five-person team in Edmonton, Calgary, Lethbridge, Red Deer, Grande Prairie or Canmore. Each case contains six complete months, five completed bank statements, a new hire, a raise, vacation and twelve fictional pay runs. Start in Practice and follow the five checks. Solve the extra question using that company’s own records.</p>
<div class="links"><a href="#practiceAB">Meet the team</a><a href="#monthExercise">Repair the month</a><a href="#journalDraft">Journal drafts</a><a href="#splitDeposit">Grouped deposits</a><a href="#catchUp">Asset repairs</a><a href="#correctTime">Correct a shift</a><a href="#compareFiles">Compare copies</a></div>
<h3>One purchase, one payment</h3>
<p>Try this in an empty fictional book. Add Pine Parts as a supplier. Enter a 100 bill with reference <b>VEN-90</b> and pay it once. Start a paid expense for the same supplier using <b>ven 90</b>. Review the matching bill and choose <b>Attach receipt instead</b>.</p>
<p>Check the existing bill number, date, amount and journal. Select a fictional PDF or photo, confirm it belongs here and attach it. The receipt appears on the bill. The saved draft closes. Cost stays at 100, only 100 leaves the bank and the supplier is owed zero. Cancel or a failed upload keeps your saved draft. A second purchase needs a reason.</p>
<div class="links"><a href="#purchaseReview">Attach a receipt</a><a href="#cutoffRevision">Refresh an approval</a><a href="#numberCheck">Check a cheque number</a></div>
<h3>Bring your practice work forward</h3><p>Versions 0.4.0 and 0.4.1 use format 3. This build uses format 4. Make a backup and move only the copy into the new, empty Books folder as described below. In your existing practice business, choose <b>Open a stocked copy</b> and <b>Start practice</b>. Your previous books stay available through the business switcher. The practice number distinguishes copies with the same name. Reset archives the selected book.</p>
<h3>Accounting checks</h3><p>Opening a copy from 0.4.1 or earlier creates a separate Before-Alder-050 checkpoint. Store it privately. Keep your original folder and verified backup. Approval now requires the exact reviewed cutoff. Review any changed entries before confirming.</p>
<h3>Also included from 0.3.3</h3><p>Check outstanding work before you lock a month or close the year. Review older locked records, see which cheque cleared and find the payment behind a historical balance.</p>
<div class="links"><a href="#reviewCutoff">Before closing</a><a href="#recoverTime">Locked hours</a><a href="#bankReview">Held bank rows</a><a href="#advanceLeave">Leave advances</a><a href="#laterActivity">Later payments</a><a href="#bill">Duplicate bills</a></div>
<div class="links"><a href="#splitRates">A dated raise</a><a href="#salaryReview">Partial salary</a><a href="#paperClear">Separate cheques</a><a href="#unfinished">Unfinished work</a><a href="#asOfInvoice">Customer copies</a></div>
<h3>Moving from 0.4.1 or earlier</h3><p>In the old portable window use <b>Save copy</b>, then <b>Back up &amp; exit</b>. Keep the original folder. Extract 0.5.0 into a new folder. Before you launch the new app, copy the verified backup to its empty <b>Books</b> folder as <b>Alder.sqlite3</b>. Sign in with your existing login and check the trial balance and an attachment. For formats 1, 2 and 3 a checkpoint is preserved alongside the converted database. Older formats are upgraded to format 4, which programs through 0.4.1 refuse to open. Keep the source folder and backup. Never send a complete backup to just one client.</p>
<h3>Where the evaluation ends</h3><p>This build is for fictional books. Regular Canadian payroll has a limited calculation option. Use manual payroll for Quebec, US or exceptional situations. Live feeds, direct deposits, tax filing, T4, W-2 and full consolidation are outside this release. Rates, deductions, reporting decisions and document requirements need review outside Alder. Books, backups and exports are unencrypted. Work on a trusted computer. Close all tabs, choose <b>Back up &amp; exit</b>, wait for completion and eject the drive.</p>
<p>Guides cover both countries. Available tools depend on the company, role and payroll permission. Use the in-app Help centre for buttons that take you to the relevant screen.</p></div>
${content}</main></div>
<script>
const q=document.getElementById('q'),norm=s=>s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')
q.addEventListener('input',()=>{
 const terms=norm(q.value.trim()).split(/\\s+/).filter(Boolean)
 let count=0
 for(const [i,s] of [...document.querySelectorAll('section')].entries()){
  let num=0
  for(const a of s.querySelectorAll('article')){
   const text=norm(a.dataset.keys+' '+a.textContent)
   a.hidden=!terms.every(t=>text.includes(t))
   if(!a.hidden){count++;num++}
  }
  s.hidden=!num
  document.querySelectorAll('nav a')[i].hidden=!num
 }
 document.querySelector('.intro').hidden=terms.length>0
 document.getElementById('count').textContent=count?count+' entries':'No matches. Try fewer words.'
 window.scrollTo(0,0)
})
</script></body></html>`
console.log('Guides',guides.length,'Both regions',items.length,'Canadian',ca.length,'US',us.length)
const name='Alder-Bookkeeping-Guide-0.5.0.html'
writeFileSync('../docs/'+name,html)
