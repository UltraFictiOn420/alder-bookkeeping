import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {guides,fieldList,topicsForBook,allowed} from './reference.js'
export const norm=s=>String(s??'').normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/(\d),(?=\d{3}\b)/g,'$1').replace(/[^a-z0-9.]+/g,' ').trim()

const dictionary=`
Accrual|Recognize income when earned or an expense when incurred. For an unpaid service, a bill can record the cost before cash moves.|bill
Accounts payable (AP)|Amounts the company owes suppliers for credit purchases. A bill increases payables and its payment clears them.|bill
Accounts receivable (AR)|Unpaid customer invoices. A sale on credit creates a receivable and a receipt reduces it.|issue
Asset|A resource controlled by the business. Bank funds and equipment are common examples.|asset
Bank reconciliation|A comparison of recorded bank movements to cleared statement transactions and the bank closing figure.|reconcile
Carrying amount|The amount recorded in the company ledger. The original document may be in another currency.|foreign
Chart of accounts|The numbered list of ledger categories. Each belongs to a class such as asset or revenue.|account
Control account|A balance supported by detailed records. For example, compare receivables to the open invoice list.|review
Cost of goods sold (COGS)|The cost of inventory consumed by sales. Record stock issues separately from revenue.|consume
Credit|Right-hand side of an entry. Usually increases liabilities, equity or revenue.|journal
Debit|Left-hand side of an entry. Usually increases assets and expenses.|journal
Depreciation|Allocation of depreciable cost over useful life. Book and tax schedules can differ.|depreciate
Dimension|A reporting label such as a project, department or cost centre. Use consistent spelling.|budget
Double entry|Every posting has equal debits and credits. Review both the accounts and amounts.|journal
Equity|The residual interest after liabilities are subtracted from assets.|opening
Expense|A cost recognized for the period. A payment may instead buy an asset or clear an existing bill.|expense
Fiscal year|The company reporting year, determined by its first month. Payroll year-to-date uses calendar dates.|range
CPP2|Second additional Canada Pension Plan contribution on eligible earnings above the first earnings ceiling up to a second limit. Alder tracks this separately from CPP.|taxSetup
TD1|Personal tax credits return. The received date goes on the profile. Canadian deductions use the actual federal and regional claim amounts in Pay & tax.|taxSetup
T4127|The Canada Revenue Agency payroll formulas publication for software developers. Each version covers specific pay dates.|cra
Cheque stock|Preprinted paper from a compatible supplier. The account details, magnetic bank line and serial numbers must already be on it.|chequeLayout
Gross pay|Base earnings plus overtime, paid leave where applicable, other earnings and signed adjustments, before deductions.|payRun
Journal|A dated entry showing which accounts changed and by how much. J numbers open the entry.|journal
Liability|An obligation owed to others, such as supplier balances or outstanding payroll deductions.|borrow
Moving average|Current carrying cost of stock divided by units on hand, used to cost stock issues.|consume
Net pay|Gross pay less employee deductions. Employer contributions are recorded separately.|payRun
Prepayment|A payment before the benefit is consumed. An asset can be released to expense as the benefit is used.|journal
Retained earnings|Accumulated results transferred into equity at closing.|yearclose
Revenue|Income earned from ordinary sales or services. Receiving an invoice payment does not record the sale twice.|issue
Trial balance|List of debit and credit balances as of a cutoff date. An equal total is one check on the ledger.|reports
Year to date (YTD)|Activity from the start of the relevant year to the selected date. Employee totals begin on 1 January.|stub
`.trim().split('\n').map(s=>s.split('|'))
export function helpIndex(){
 return [...topicsForBook(),...fieldList().map(([k,title,text])=>({id:'field-'+k,group:'Field index',title,keywords:k,steps:[text]})),...dictionary.map(([title,text,k])=>({id:'term-'+title,group:'Glossary',title,keywords:'definition',steps:[text],related:k}))]
}
export function routeButton(g){
 if(!g.route||!allowed(g))return ''
 const [a,v]=g.route.split('~')
 const label=a==='go'?'Open '+v:a==='section'?'Open '+v.split('/')[1]:a==='report'?'Open report':g.title
 return btn(a,label,'ArrowUpRight','primary',v)
}
export function guideBody(g){
 return `<div class="guide"><div class="eyebrow">${h(g.group)}</div><ol>${g.steps.map(s=>'<li>'+h(s)+'</li>').join('')}</ol>${g.example?'<h3>'+(g.group==='Report index'?'What you’ll see':'Example')+'</h3><p>'+h(g.example)+'</p>':''}${g.check?'<h3>What to check</h3>'+note(g.check):''}</div>`
}
export function showGuide(id){
 const all=helpIndex(),g=all.find(x=>x.id===id)
 if(!g)throw Error('Open Help to find an available topic.')
 const near=all.filter(x=>g.related?x.id===g.related:x.group===g.group&&x.id!==g.id&&x.route).slice(0,3)
 modal(g.title,guideBody(g)+fieldLinks(g)+`<div class="row">${near.map(t=>btn('guide',t.title,'','link',t.id)).join('')}</div><footer>${btn('go','All help','BookOpen','outline','Help')}${btn('print','Print','Printer','outline')}${routeButton(g)}</footer>`,true)
}
const box=(g)=>`<button class="helpitem" data-act="guide" data-val="${h(g.id)}"><small>${h(g.group)}</small><b>${h(g.title)}</b><span>${h(g.steps[0])}</span></button>`
export function helpPage(){
 const data=helpIndex(),cats=['All',...new Set(data.map(x=>x.group))],q=norm(S.query),words=q.split(' ').filter(x=>!['how','do','i','the','to','a','can','my','when','is','where'].includes(x)),group=cats.includes(S.filter)?S.filter:'All'
 const list=data.filter(x=>group==='All'||x.group===group).map(o=>[o,norm([o.title,o.group,o.keywords,...o.steps,o.example,o.check].join(' '))]).filter(([,s])=>words.every(w=>s.includes(w))).map(([o])=>o)
 if(q)list.sort((a,b)=>Number(norm(b.title).includes(q))-Number(norm(a.title).includes(q)))
 const starter=!q&&group==='All'
 return heading('Help centre','Offline guidance for your company · F1 opens help while you work',btn('search','Find a record','Search','outline'))+
 `<section class="helphead"><div><small>ALDER BOOKKEEPING &nbsp; / &nbsp; REFERENCE</small><h2>What would you like to do?</h2></div><div class="helpinput">${icon('Search',20)}<input type="search" id="query" autocomplete="off" aria-label="Search help" placeholder="Try net pay, bank match or invoice" value="${h(S.query)}"></div>
 <div class="row">${['employee','payRun','reconcile','portable'].map(id=>btn('guide',({employee:'Add an employee',payRun:'Run payroll',reconcile:'Match the bank',portable:'Back up my books'})[id],'','quick',id)).join('')}</div></section>
 ${tabs(cats,group,'helpFilter')}<div class="spread"><h2>${starter?'Browse the reference':h(group==='All'?'Search results':group)}</h2><small aria-live="polite">${list.length} topics</small></div>`+
 (list.length?(starter?`<div class="helpgrid">${cats.slice(1).map(c=>{const entries=data.filter(x=>x.group===c);return `<button class="helpitem category" data-act="helpFilter" data-val="${h(c)}"><div class="spread"><small>${entries.length} topics</small>${icon('ArrowUpRight')}</div><b>${h(c)}</b><span>${h(entries.slice(0,3).map(x=>x.title).join(' · '))}</span></button>`}).join('')}</div>`:`<div class="helpgrid">${list.map(box).join('')}</div>`):panel('',empty('Try fewer words, a field name, or choose All to search every section.')+'<div class="pad">'+btn('go','Clear search','','outline','Help')+'</div>'))
}
function currentGuide(el){
 let a=el.dataset.action
 if(a==='order')a=el.elements.kind?.value==='Purchase order'?'po':'order'
 if(a==='issue')a={Invoice:'issue',Bill:'bill',Expense:'expense'}[el.elements.kind?.value]
 if(a==='contact'&&el.elements.kind?.value==='Supplier')a='supplier'
 return guides.find(g=>g.id===({purchaseReceipt:'purchaseReview',issueCheques:'cheques',chequeState:'stockHistory',installRates:'cra',ratePreference:'cra',rateImport:'importRates',withdrawTime:'timeDecision',skipPlan:'postPlan',stopPlan:'postPlan',changeContact:'editContact',cancelOrder:'order',staffGrant:'access',complete:'task',setup:'password',login:'password'}[a]||a))
}
const fieldKey=x=>x.type==='file'&&x.name!=='rateFile'?(x.id==='csvFile'?'csvFile':'file'):x.hasAttribute('data-match')?'row':x.name||x.getAttribute('aria-label')?.toLowerCase()
export function explainForm(){
 const form=$('#dialog form:not([hidden])')||$('main form[data-action=reconcile]')
 if(!form)return false
 const old=$('#fieldTips')
 if(old){old.remove();return true}
 const guide=currentGuide(form),fieldData=new Map(fieldList().map(([k,t,d])=>[k,[t,d]])),entries=new Map()
 for(const x of all('input:not([type=hidden]),select,textarea',form)){
  const key=fieldKey(x),v=fieldData.get(key)
  const label=x.closest('label')?.firstChild?.textContent?.trim()||x.getAttribute('aria-label')||v?.[0]||key
  if(v&&!entries.has(key))entries.set(key,[label,v[1]])
 }
 form.insertAdjacentHTML('afterbegin',`<section class="tips" id="fieldTips"><div class="spread"><h3>Help for this form</h3>${btn('tips','Hide help','X','outline small')}</div>${guide?guideBody(guide):''}<h3>Field guide</h3>${[...entries.values()].map(([label,d])=>`<details><summary>${h(label)}</summary><p>${h(d)}</p></details>`).join('')}</section>`)
 $('#fieldTips').scrollIntoView({block:'start'});return true
}


const jumps=[
 ['employee','Employee profile','first middle last preferred pronouns birth email mobile phone street unit city homeRegion postal homeCountry emergencyName emergencyPhone relationship job department manager location costCentre provider benefitPlan filingStatus taxLocality hire end reviewDate status category basis cycle method rate otRate standard vacationCredit sickCredit openingVacation openingSick federalForm regionalForm govLast bankLast notes region locality classification code'],
 ['hours','Record time','regular overtime sick vacation note tag day'],
 ['leave','Adjust leave','hours bank note'],
 ['staffNote','Employee note','topic note'],
 ['contact','Customer','email phone mobile person terms taxNote website reference address notes'],
 ['supplier','Supplier','email phone mobile person terms taxNote website reference address notes'],
 ['create','New business','name country currency region framework structure fiscal classification locality tax_area payroll registrations timezone'],
 ['issue','Invoice','ref day due currency evidence tax memo contact code amount'],
 ['bill','Bill','ref day due currency evidence tax memo contact code amount recover'],
 ['order','Quote','item qty price discount expires'],
 ['journal','Journal entry','kind debit credit account memo tag day'],
 ['transfer','Bank transfer','fromBank toBank fee feeCode amount ref memo'],
 ['rule','Tax rule','region version day end source scope verified pct taxType'],
 ['account','New account','code name kind control'],
 ['task','Task','name day owner'],
 ['preview','Bank CSV','csv csvFile'],
 ['range','Date range','start end'],
 ['budget','Budget','code name amount tag'],
 ['asset','Buy equipment','residual months amount'],
 ['receive','Receive stock','sku units amount'],
 ['upload','Attach evidence','journal file category'],
 ['member','Company access','role name'],
 ['password','Change passphrase','password new']
]
function fieldLinks(g){
 if(!g.id.startsWith('field-'))return ''
 const key=g.id.slice(6)
 const buttons=jumps.filter(([id,label,keys])=>keys.split(' ').includes(key)).map(([id,label])=>{
  const t=guides.find(y=>y.id===id)
  if(!allowed(t))return ''
  if(id==='issue'&&!evt('Customer').length||id==='bill'&&(!evt('Supplier').length||key==='recover'&&S.data.book.country!=='CA')||id==='order'&&!evt('Customer').length||id==='leave'&&!S.data.staff.length)return ''
  return btn('fieldJump',label,'ArrowUpRight','outline small',id+'|'+key)
 }).join('')
 if(!buttons)return ''
 return '<h3>Show this field in</h3><div class="row">'+buttons+'</div>'
}
export function jumpTarget(value){
 const [id,key]=value.split('|'),g=guides.find(t=>t.id===id)
 if(!g||!allowed(g))throw Error('Choose a form available for this company.')
 return [...g.route.split('~').concat('').slice(0,2),key]
}
export function revealField(key){
 const x=all('dialog input:not([type=hidden]),dialog textarea,dialog select').find(y=>fieldKey(y)===key)
 if(!x)return
 for(let el=x.parentElement;el;el=el.parentElement)if(el.tagName==='DETAILS')el.open=true
 x.focus({preventScroll:true});x.scrollIntoView({block:'center'})
 x.classList.add('highlight')
 x.addEventListener('blur',()=>x.classList.remove('highlight'),{once:true})
}

