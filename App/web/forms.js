import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {itemSection,itemsValue,updateTotal} from './commerce.js'
import {ops} from './pages.js'
import {staffValues} from './staff.js'
const optional=(key,name,v='')=>input(key,name,v,'text','data-opt')
const memo=()=>input('memo','Description')
const tag=()=>optional('tag','Project / department · optional')
const bank=(card=false)=>select('bank','Payment account',bankList(card))
const review='Review entry'
const confirmInput=word=>input('confirm','Type '+word+' to confirm')
function fx(curr=S.data.book.currency){
 return `<div class="full fx fields" ${curr===S.data.book.currency?'hidden':''}>${optional('rate',S.data.book.currency+' per foreign unit')+optional('quote','Rate source / reference')}${full(note('Verify cross-border documentation, place of supply, registration, nexus and permanent establishment.'))}</div>`
}
export function journalLine(){
 return `<div class="jline"><select aria-label="Account" data-code required>${opts([['','Select account'],...acList(a=>!a.control||['bank','card'].includes(a.control))])}</select>
 <input aria-label="Debit" placeholder="Debit" inputmode="decimal" data-debit><input aria-label="Credit" placeholder="Credit" inputmode="decimal" data-credit>${square('removeLine','X','Remove line')}</div>`
}
export function updateDifference(){
 let total=0n
 for(const el of all('.jline')){
  for(const side of ['debit','credit']){
   let v=$('[data-'+side+']',el).value.trim()||'0'
   if(!/^[0-9]{1,10}(\.[0-9]{1,2})?$/.test(v)){$('#difference').textContent='Check amounts';return}
   let [i,d='']=v.split('.')
   total+=(BigInt(i)*100n+BigInt(d.padEnd(2,'0')))*(side==='debit'?1n:-1n)
  }
 }
 $('#difference').textContent=total?'Difference · '+cash(total):'Debits equal credits'
}
export const component=()=>`<div class="component">${select('taxType','Component',S.data.taxTypes)}${amt('Rate %','pct')}${square('removeLine','X','Remove component')}</div>`
export function issue(kind,source=null){
 const sale=kind==='Invoice',expense=kind==='Expense',d=S.data
 const ok=evt('Approval').map(e=>e.parent)
 const rules=evt('Rule').filter(e=>ok.includes(e.id)).map(e=>[e.id,e.ref+' · '+e.data.region+' · '+e.data.components.map(x=>x.type+' '+x.rate+'%').join(' + ')])
 const parties=eventList(sale?'Customer':'Supplier')
 if(!parties.length){modal('Add a contact first',`<p>You need a ${sale?'customer':'supplier'} for this document.</p>${btn('contact','Add contact','Plus','primary',sale?'Customer':'Supplier')}`);return}
 const due=new Date();due.setDate(due.getDate()+30)
 form('issue','New '+kind.toLowerCase(),hidden('kind',kind)+
 select('contact',sale?'Customer':'Supplier',parties,source?.data.contact)+input('ref',kind+' reference')+when()+
 (expense?bank(true):input('due','Due date',iso(due),'date'))+input('memo','Description',source?.data.memo||'')+select('currency','Document currency',S.session.currencies,source?.data.currency||d.book.currency)+fx(source?.data.currency||d.book.currency)+
 itemSection(sale,source)+
 select('tax','Tax treatment',[['','Choose treatment'],...rules,...d.treatments])+input('evidence','Tax basis / evidence')+
 (d.book.country==='CA'&&!sale?full('<label class="check"><input type="checkbox" name="recover">Claim all eligible GST/HST or QST on this purchase. I verified eligibility.</label>'):'')+
 full(optional('tag','Project / department',source?.data.tag||''))+full(note('Use Tax centre to set up approved rates. Verify the tax evidence and registration before posting.')),review,true)
 if(!source)$('dialog form footer').insertAdjacentHTML('afterbegin',btn('storeWork','Save unfinished draft','FileText','outline'))
 if(source){
  updateTotal();for(const x of all('#items input'))x.readOnly=true
  for(const x of all('#items select,#dialog [name=contact],#dialog [name=currency]'))for(const o of x.options)o.disabled=!o.selected
  for(const x of all('[data-act=addItem],[data-act=deleteItem]'))x.hidden=true
 }
}
function operation(a){
 const def=ops.find(x=>x[0]===a)
 const ids=a==='repay'?'Loan':a==='depreciate'?'Asset':''
 if(ids&&!evt(ids).length){toast('Record a '+ids.toLowerCase()+' first.');return}
 const inputs={
 receive:()=>input('sku','SKU')+input('units','Units','','number','min="1"')+amt('Total cost, including nonrecoverable taxes')+bank(),
 consume:()=>input('sku','SKU')+input('units','Units sold','','number','min="1"')+full(note('This records cost and inventory only. Record the associated sale separately.')),
 asset:()=>amt('Capitalised cost')+amt('Residual value','residual','0')+input('months','Useful life in months','60','number','min="1" max="600"')+bank(),
 depreciate:()=>select('id','Asset',eventList('Asset'))+full(note('Use the next uncharged month, starting with the acquisition month. Book depreciation is separate from tax.')),
 borrow:()=>amt('Loan proceeds')+bank(),
 repay:()=>select('id','Loan',eventList('Loan'))+amt('Principal paid')+amt('Interest paid','interest','0')+bank(),
 remit:()=>amt('Payroll amount remitted')+bank(),
 payroll:()=>amt('Gross wages')+bank()+full(note('Enter final amounts from an approved payroll register. No withholdings are calculated.'))+
 ['employee','employer'].map(side=>full(`<h3>${side==='employee'?'Employee deductions':'Employer contributions'}</h3>`)+S.data[side].map(k=>amt(k,side+'_'+k,'',true)).join('')).join(''),
 budget:()=>select('code','Account',acList(a=>['Expense','Revenue'].includes(a.kind)))+amt('Monthly target')+full(note('Use the first day of the month. Reuse a scenario and dimension with a new reference to update its target.'))
 }
 form(a,def[1],input('ref','Unique reference')+when(a==='budget'?iso().slice(0,8)+'01':iso())+
 input('name',a==='budget'?'Scenario':'Description')+tag()+inputs[a](),a==='budget'?'Save budget':review,true)
}
export async function openForm(a,v){
 const d=S.data,s=S.session,b=d?.book
 switch(a){
 case 'create':
  form(a,'Create a business',full(input('name','Legal business name'))+select('country','Country',[['CA','Canada'],['US','United States']])+
  select('region','Province / territory / state',s.regions.CA)+select('framework','Accounting framework',s.frameworks.CA)+select('currency','Functional currency',s.currencies)+
  input('structure','Legal structure','Corporation')+select('fiscal','First month of fiscal year',Array.from({length:12},(_,i)=>[i+1,new Date(2026,i,1).toLocaleString('en',{month:'long'})]))+
  optional('classification','Tax classification')+optional('locality','Local jurisdiction')+optional('tax_area','Tax jurisdictions')+optional('payroll','Payroll jurisdictions')+
  optional('registrations','Registrations · omit private IDs')+optional('timezone','Time zone',Intl.DateTimeFormat().resolvedOptions().timeZone)+
  full(note('Accrual ledger. Framework labels are descriptive. Confirm the currency and jurisdiction carefully. They are fixed at creation.')),'Create business',true);break
 case 'practice':form(a,'Create a practice company',full(select('scenario','Choose a fictional business',Object.entries(s.scenarios).map(([n,[name,co,r]])=>[n,n+' · '+name+' ('+co+'–'+r+')'])))+full(note('Each company begins with fictional invoices, payments and bills. Practice stays separate from your clients.')),'Start practice');break
 case 'reset':form(a,'Reset '+b.name,full(note('Archive this practice ledger and its lesson history. A fresh copy opens with new sample records.'))+full(confirmInput('RESET')),'Reset practice');break
 case 'period':form('range','Reporting period',full(`<div class="row">${[['month','Month'],['quarter','Quarter'],['year','Fiscal year'],['six','6 months']].map(([k,t])=>btn('preset',t,'','outline small',k)).join('')}</div>`)+
 input('start','From',S.start,'date')+input('end','Through',S.end,'date'),'Apply dates');break
 case 'journal':form(a,'New journal entry',select('kind','Entry type',['Journal','Opening','Adjustment','Accrual','Prepayment'])+when()+memo()+tag()+
  full(`<div id="lines">${journalLine()+journalLine()}</div><div class="spread">${btn('addLine','Add line','Plus','outline small')}<strong id="difference">Enter debits and credits</strong></div>`)+
  full(note('Use the related workflow for receivables, payables and other controlled accounts.')),review,true);break
 case 'account':form(a,'Add account',input('code','Account code')+input('name','Account name')+select('kind','Class',['Asset','Liability','Equity','Revenue','Expense'])+
  select('control','Role',[['general','General'],['bank','Bank or cash · asset'],['card','Credit card · liability']]),'Create account');break
 case 'issue':issue(v);break
 case 'settle':{
  const e=eventBy(v),doc=d.documents.find(x=>x.id==v)
  form(a,(e.kind==='Invoice'?'Receive payment · ':'Pay bill · ')+e.ref,hidden('id',v)+when()+input('ref','Payment reference')+amt('Amount · '+e.data.currency,'amount',minor(doc.open))+bank()+fx(e.data.currency)+full(note('Records a completed payment. No money is transferred.')),review);break}
 case 'credit':form(a,'Full credit · '+eventBy(v).ref,hidden('id',v)+when()+input('ref','Credit note reference')+full(input('memo','Reason')),review);break
 case 'reverse':form(a,'Reverse J'+v,hidden('id',v)+when()+input('memo','Reason'),review);break
 case 'task':form(a,'New task',full(input('name','What needs attention?'))+input('day','Due date',iso(),'date')+optional('owner','Assigned to'),'Add task');break
 case 'complete':form(a,'Complete task',hidden('id',v)+full(optional('note','Completion note')),'Mark complete');break
 case 'review':form(a,'Independent review · J'+v,hidden('id',v)+full(input('note','Review findings')),'Record review');break
 case 'rule':form(a,'New tax rule version',input('name','Rule name')+input('version','Version','1')+select('region','Place of supply / sourced state',s.regions[b.country],b.region)+input('scope','Locality, supply class and sourcing')+
  input('day','Effective from',iso(),'date')+input('end','Last date · optional','','date','data-opt')+input('source','Official source','', 'url','placeholder="https://…"')+
  input('verified','Last checked',iso(),'date')+full(`<div id="components">${component()}</div>${btn('addComponent','Add component','Plus','outline small')}`)+full(note('Each percentage uses the same exclusive base. For other bases, stop and seek review.')),'Propose version',true);break
 case 'approve':form(a,'Approve version',hidden('id',v)+full(note(eventBy(v).ref+' · Confirm the authority, registration, scope and effective dates. This approval is final.'))+full(confirmInput('APPROVE')),'Approve');break
 case 'journalPreview':form('journalPreview','Review a journal CSV',full('<label>Choose CSV<input type="file" accept=".csv,text/csv" id="csvFile"></label>')+
  full('<label>Or paste journal lines<textarea name="csv" required rows="7">reference,date,kind,description,account,debit,credit,dimension\n</textarea></label>')+full(note('Repeat the reference, date, type and description on each line. Use Opening, Journal, Adjustment, Accrual or Prepayment. Each group must balance.')),'Preview journals',true);break
 case 'candidates':{
  const t=d.caReference
  modal('CRA reference windows',note(t.notice)+full(select('area','Confirmed place of supply',s.regions.CA,b.region))+`<div id="rates"></div><p class="wrap">${h(t.source)}</p>`)
  const set=()=>{$('#rates').innerHTML=t.windows.map((r,i)=>r.regions.includes($('[name=area]').value)?btn('candidate',r.type+' '+r.rate+'% · '+r.day+' – '+r.end,'ArrowRight','result',i):'').join('')}
  $('[name=area]').addEventListener('change',set);set();break}
 case 'candidate':{
  const t=d.caReference,r=t.windows[Number(v)],region=$('[name=area]').value
  await openForm('rule','')
  const defaults={name:region+' '+r.type+' '+r.day,version:t.version,region,day:r.day,end:r.end,source:t.source,verified:t.verified,taxType:r.type,pct:r.rate}
  for(const [k,value] of Object.entries(defaults))$('#dialog [name="'+k+'"]').value=value
  $('#dialog [name=scope]').focus();break}
 case 'import':form('preview','Review statement import',full(select('bank','Account',bankList(true),S.bank))+full('<label>Choose CSV<input type="file" accept=".csv,text/csv" id="csvFile"></label>')+
  full('<label>Or paste rows with this header<textarea name="csv" required rows="7">date,description,amount,reference\n</textarea></label>')+full(note('Use YYYY-MM-DD dates, negative withdrawals and unique references. The first statement starts at zero. Importing never posts a journal.')),'Preview rows',true);break
 case 'upload':{
  const entries=[...new Map(d.lines.map(l=>[l.journal,'J'+l.journal+' · '+l.memo])).entries()].reverse()
  form(a,'Attach evidence',full(select('journal','Journal',entries,v))+full(select('category','Category',['Receipt','Invoice','Statement','Contract','Payroll','Tax','Schedule','Other']))+
  full('<label>PDF, JPEG or PNG · up to 4 MiB<input type="file" required id="evidence" accept=".pdf,.png,.jpg,.jpeg"></label>')+
  full(note('Use trusted files only. The same file name and journal creates another version.')),'Attach file');break}
 case 'member':form(a,'Manage company access',input('name','Login')+select('role','Access',['Viewer','Bookkeeper','Reviewer','Remove'])+
 full(input('password','Initial passphrase · new users only','','password','data-opt autocomplete="new-password" minlength="12"'))+full(note('An existing user receives the selected access immediately. Reviewers can also post and approve rules.')),'Apply access');break
 case 'yearclose':form(a,'Close fiscal year',full(note('Transfer all unclosed income and expense accounts through the fiscal year-end to retained earnings and lock those dates permanently. Verify adjustments and controls first.'))+input('day','Fiscal year-end','','date')+confirmInput('CLOSE'),review);break
 case 'taxpayment':form(a,'Tax remittance',input('ref','Reference')+when()+input('memo','Authority and filing period')+bank()+amt('Cash paid')+(b.country==='CA'?amt('Input tax applied','recovery','0'):'')+full(note('Record a completed remittance. Confirm the eligible amounts and matched authority separately.')),review);break
 case 'advance':case 'combine':{
  const eligible=s.books.filter(x=>x.id!==S.id&&x.role==='Owner'&&!x.practice&&x.currency===b.currency).map(x=>[x.id,x.name+' · '+x.region])
  if(!eligible.length){modal('Two companies required',note('Choose two client books you own with the same functional currency. Practice companies are excluded.'));break}
  form(a,a==='advance'?'Intercompany cash advance':'Combined trial balance',full(select('other','Other company',eligible))+
   (a==='advance'?when()+input('ref','Shared reference')+amt('Advance · '+b.currency)+input('memo','Reason')+full(note('Posts to both primary bank accounts and related-party balances. Confirm authorization, documentation, tax and transfer pricing.')):full(input('end','Through',S.end,'date'))),a==='advance'?review:'Combine');break}
 case 'lock':form(a,'Lock accounting period',full(note('Permanent for this ledger. Review all statements and open tasks first. No entry can post on or before the chosen date.'))+
  input('day','Lock through',S.end,'date')+confirmInput('LOCK'),'Lock period');break
 case 'password':form(a,'Change passphrase',full(input('password','Current passphrase','','password','autocomplete="current-password"'))+full(input('new','New passphrase','','password','minlength="12" autocomplete="new-password"')),'Save and sign out');break
 case 'mfa':{
  const {secret}=await api('secret')
  form(a,'Set up an authenticator',full(note('Add this key to your authenticator using time-based six-digit codes. Store a secure recovery copy. You will sign out after setup.'))+
  full(input('secret','Setup key',secret,'text','readonly'))+input('password','Current passphrase','','password')+input('otp','Six-digit code'),'Enable and sign out');break}
 case 'op':operation(v);break
 default:throw new Error('Choose an available action.')
 }
}
export async function values(el){
 const p=Object.fromEntries(new FormData(el).entries()),a=el.dataset.action
 if(['issue','order'].includes(a))itemsValue(el,p)
 if(a==='journal')p.lines=all('.jline',el).map(l=>({code:$('[data-code]',l).value,debit:$('[data-debit]',l).value,credit:$('[data-credit]',l).value}))
 if(a==='rule'){
  p.components=all('.component',el).map(l=>({type:$('select',l).value,rate:$('input',l).value}))
  delete p.pct;delete p.taxType
 }
 if(a==='payroll'){
  for(const side of ['employee','employer']){
   p[side]={}
   for(const k of S.data[side]){p[side][k]=p[side+'_'+k];delete p[side+'_'+k]}
  }
 }
 if(a==='reconcile'){
  p.pairs=all('[data-match]',el).filter(x=>x.value&&x.dataset.day<=p.day).map(x=>({row:x.dataset.match,line:x.value}))
  for(const k of Object.keys(p))if(k.startsWith('row'))delete p[k]
 }
 if(a==='account'&&p.control==='general')p.control=''
 if(a==='staffGrant')p.enabled=p.enabled==='yes'
 if(a==='payRun')staffValues(el,p)
 if(a==='upload'||a==='personnelFile'){
  const file=$('#evidence').files[0]
  if(file.size>4194304)throw new Error('Choose a file up to 4 MiB.')
  p.name=file.name
  p.bytes=await new Promise((resolve,reject)=>{let reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=()=>reject(new Error('Unable to read file.'));reader.readAsDataURL(file)})
 }
 return p
}

