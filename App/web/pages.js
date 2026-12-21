import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {helpPage} from './help.js'
import {planList} from './plans.js'
import {orderList,current} from './commerce.js'
import {staffPage} from './staff.js'
import {chequePage} from './cheques.js'
import {overview,activity,pending,period,subt} from './overview.js'
const add=(a,t,v='')=>can()?btn(a,t,'Plus','primary',v):''
const goReport=t=>btn('report',t,'FileBarChart','outline',t)
export const match=(...parts)=>!S.query||parts.join(' ').toLowerCase().includes(S.query.toLowerCase())
function searchBox(label='Filter records'){
 return `<div class="filter">${icon('Search',16)}<input id="query" type="search" aria-label="${h(label)}" placeholder="${h(label)}" value="${h(S.query)}"></div>`
}
const toolbar=(left,right='')=>`<div class="toolbar"><div class="row">${left}</div><div class="row">${right}</div></div>`
import {bankIssues,recoveryForm,recoverNotice} from './guard.js'
import {tradeAction} from './settlement.js'
import {workList} from './work.js'
function trades(sale){
 const kind=sale?'Invoice':'Bill',part=sale?'Customer':'Supplier',expense=!sale&&S.filter==='Expenses'
 const has=evt(part).length
 const list=S.data.documents.filter(e=>e.kind===(expense?'Expense':kind)&&match(e.ref,e.data.name,e.data.memo,...(e.data.items||[]).map(x=>x.item))
  &&(S.filter==='All'||expense||S.filter==='Open'&&e.open||S.filter==='Overdue'&&e.open&&e.late>0||S.filter==='Settled'&&!e.open))
 let top=add('contact',part,part)
 if(has)top+=(sale?'':add('issue','Expense','Expense'))+add('issue',kind,kind)
 return heading(S.page,'Through '+date(S.end,true)+' · Original document currency',period()+top)+workList(sale)+
 panel(S.filter==='All'?'':S.filter+' · '+list.length,toolbar(tabs(['All','Open','Overdue','Settled',...(sale?[]:['Expenses'])],S.filter,'filter'),searchBox())+
 table(['Document',part,'Issued','Due','Status','#Total','#Open',''],list.reverse().map(e=>{
 const d=e.data,c=d.currency
 return [docLink(e)+(d.opening?' '+badge('Opening','gold'):''),h(d.name),date(d.issued||e.day,true),expense?'—':date(d.due,true),e.open?e.late>0?badge('Overdue','red'):badge('Open','gold'):badge('Settled','green'),
 cash(d.gross,c)+' '+c,cash(e.open,c),tradeAction(e,sale)]
 }),has?'No matching documents.':'Add a '+part.toLowerCase()+' before entering a document.','docList'))+orderList(sale)
}
function contacts(){
 return heading('Contacts','Customer and supplier records',add('contact','Customer','Customer')+add('contact','Supplier','Supplier'))+
 panel('',toolbar(searchBox('Search people and businesses'),goReport('Party statements'))+
 table(['Name','Type','Email','Phone','Address',''],S.data.events.filter(e=>['Customer','Supplier'].includes(e.kind)&&match(e.ref,e.kind,...Object.values(current(e).data))).map(e=>[
 btn('contactView',e.ref,'','link',e.id),badge(e.kind),h(current(e).data.email),h(current(e).data.phone),h(current(e).data.address),btn('statement','Statement','','link',e.id)])))
}
function accounting(){
 const data=S.data
 const rows=new Set(data.lines.filter(l=>match(l.memo,l.code,l.kind,l.tag,l.journal)).map(l=>l.journal))
 return heading('Accounting','All posted entries · '+data.book.currency,(can()?btn('journalPreview','Import CSV','Upload','outline'):'')+add('account','Account')+add('journal','Journal entry'))+
 workList('journal')+panel('',toolbar(tabs(['Journal','Chart of accounts','Drafts & recurring','Audit trail'],S.tab),searchBox())+
 (S.tab==='Drafts & recurring'?planList():S.tab==='Journal'?activity(data.lines.filter(l=>rows.has(l.journal)),Infinity):S.tab==='Chart of accounts'?
 table(['Code','Account','Class','Posting','#Balance'],data.accounts.filter(a=>match(a.name,a.code,a.kind)).map(a=>[
 btn('accountDetail',a.code,'','link',a.code),h(a.name),h(a.kind),a.control&&!['bank','card'].includes(a.control)?badge('Subledger'):badge('Direct','green'),cash(data.balances[a.code])]),'No matching accounts.')+
 `<p class="caption">All dates · Debit balances are positive. Credit balances are negative.</p>`:
 table(['Time · UTC','Actor','Action','Record'],data.audit.filter(a=>match(a.name,a.action,a.detail)).map(a=>[h(a.stamp.slice(0,19).replace('T',' ')),h(a.name),h(a.action),h(a.detail)]))))
}
export function reportData(){
 const r=S.data.reports[S.report]||S.data.reports['Income statement'],field=r.columns.indexOf('Account')
 const rows=r.rows.filter(row=>(!S.account||field<0||row[field]===S.account)&&(!S.query||match(...row.map((v,i)=>S.data.moneyColumns.includes(r.columns[i])&&typeof v==='number'?[minor(v),cash(v),cash(v,S.data.book.currency,false)].join(' '):v))))
 if(S.sort!=null){
  const k=S.sort
  const totals=[]
  if(S.report==='Cash flow analysis'&&rows.at(-1)?.[0]==='Net movement')totals.push(rows.pop())
  if(r.columns[0]==='Account')while(rows.length&&rows.at(-1)[0]===''&&['Total','Net income','Total assets','Liabilities and equity'].includes(rows.at(-1)[1]))totals.unshift(rows.pop())
  rows.sort((a,b)=>S.direction*(typeof a[k]==='number'?(a[k]<b[k]?-1:a[k]>b[k]?1:0):String(a[k]).localeCompare(String(b[k]))))
  rows.push(...totals)
 }
 return {...r,rows}
}
function reports(){
 const r=reportData(),isMoney=k=>S.data.moneyColumns.includes(k)
 const headers=r.columns.map((k,i)=>`<th scope="col" ${S.sort===i?'aria-sort="'+(S.direction===1?'ascending':'descending')+'"':''} class="${isMoney(k)?'num':''}"><button data-act="sort" data-val="${i}">${h(k)} ${S.sort===i?(S.direction===1?'↑':'↓'):''}</button></th>`).join('')
 const rows=r.rows.map(row=>`<tr>${row.map((val,i)=>{
 const k=r.columns[i]
 return `<td class="${isMoney(k)?'num':''}">${k==='Account'&&val?btn('accountDetail',val,'','link',val):
 k==='Journal'?lineLink(val):isMoney(k)?cash(val,S.data.book.currency,false):h(val)}</td>`
 }).join('')}</tr>`).join('')
 const tools=`<select id="report" aria-label="Report">${opts(Object.keys(S.data.reports),S.report)}</select>`+period()
 return heading('Reports',subt(),btn('savedReports','Views','BookMarked','outline')+btn('export','CSV','Download','outline')+btn('workbook','Excel','FileText','outline')+btn('print','Print / PDF','Printer','outline'))+
 toolbar(tools,searchBox('Filter report'))+
 (S.report==='General ledger'?`<select id="ledgerFilter" aria-label="Filter account">${opts([['','All accounts'],...acList(()=>true)],S.account)}</select>`:'')+
 panel(S.report,`<div class="printhead">${h(S.data.book.name)} · ${h(subt())}</div>
 ${r.note?`<p class="caption">${h(r.note)}</p>`:''}${S.query?note('Filtered view. Any totals shown are for the entire report.'):''}
 ${rows?`<div class="scroll"><table class="report"><thead><tr>${headers}</tr></thead><tbody>${rows}</tbody></table></div>`:S.report==='Canadian deductions'&&S.data.payday&&S.data.book.region==='QC'?note('This company uses a manual training register.')+btn('report','Employee pay breakdown','','link','Employee pay breakdown'):empty('No matching balances or transactions.')}`,badge(S.data.book.currency))
}
import {bankChoices} from './matching.js'
function banking(){
 const list=bankList(true)
 if(!list.some(x=>x[0]===S.bank))S.bank=list[0][0]
 const data=S.data,k=S.bank
 const cleared=new Set(data.matches.map(x=>x.line)),matched=new Set(data.matches.map(x=>x.bankrow))
 const numbers=new Map()
 for(const x of data.instruments)if(x.active)numbers.set(x.line,[...(numbers.get(x.line)||[]),x.serial])
 const bankMemo=l=>(numbers.has(l.id)?'Cheque '+numbers.get(l.id).join(', ')+' · ':'')+l.memo
 const available=data.lines.filter(x=>x.code===k&&!cleared.has(x.id))
 const picker=bankChoices(available)
 const pendingBank=data.bankOpen.filter(x=>!x.excluded)
 const recover=!!S.bankRecovery&&senior()&&pendingBank.some(x=>x.bank===k&&x.held&&x.locked&&!x.late)
 const rows=pendingBank.filter(x=>x.bank===k&&(recover?x.held&&x.locked&&!x.late:!x.held)).map(x=>eventBy(x.id))
 const last=evt('Reconciliation').filter(x=>x.data.bank===k).at(-1)
 const opening=last?.data.ending||0
 return heading('Banking','Reconcile signed statement movements to posted ledger lines.',btn('go','Cheques','Printer','outline','Cheques')+goReport('Bank reconciliation')+add('transfer','Transfer / card payment')+add('import','Import CSV'))+
 toolbar(`<select id="bank" aria-label="Bank account">${opts(list.map(([code,label])=>[code,label+' · '+pendingBank.filter(x=>x.bank===code).length+' pending']),k)}</select>`,`<b>Ledger &nbsp; ${cash(data.balances[k])}</b>`)+
 toolbar(goReport('Bank to books'),goReport('Outstanding bank items')+(senior()&&last?btn('swapMatches','Correct links','Link','outline small',k):''))+bankIssues(k)+
 panel(recover?'Recover a locked statement':'Statement matching',`<form data-action="${recover?'recoverBank':'reconcile'}" data-key="${crypto.randomUUID()}">${hidden('bank',k)}
 <p class="caption">Opening balance ${cash(opening)} ${last?' · Last statement '+date(last.day,true):' · Include any opening entry on the first statement.'} Verify every proposed match.</p>
 ${table(['Date','Description','#Amount','Matching ledger line'],rows.map(x=>{
 return [date(x.day,true),h(x.data.memo)+'<br><small>'+h(x.data.reference||x.ref)+'</small>'+(senior()&&!recover?'<br>'+btn('bankReview','Review row','','outline small',x.id):''),cash(x.data.amount),picker(x)]
 }),'No rows ready for matching. Check exceptions above or import a CSV.')}
 ${recover?recoveryForm():''}
 ${can()?`<div class="inline-form">${input('day','Statement end',recover?data.book.locked:iso(),'date')}${amt('Signed closing balance','ending')}<button class="btn primary">${recover?'Record recovery':'Reconcile'}</button></div><div class="error" role="alert" hidden></div>`:''}</form>`,badge(rows.length+' pending'))+
 panel('Uncleared ledger lines',table(['Date','Journal','Description','#Movement'],available.slice().reverse().map(l=>[date(l.day,true),lineLink(l.journal),h(bankMemo(l)),cash(l.amount)])))
}
function tax(){
 const rules=evt('Rule'),ok=evt('Approval').map(x=>x.parent)
 return heading('Tax centre',S.data.book.country==='CA'?'Canada · GST, HST and provincial levies':'United States · Sales and use taxes',senior()?btn('taxpayment','Remittance','Landmark','outline')+add('rule','New version'):'')+
 note('Rates require local verification and approval. Confirm registration, place of supply, taxability and dates. The working paper is not a return.')+
 toolbar(goReport('Tax working paper')+goReport('Tax controls')+goReport('Tax by authority')+(senior()&&S.data.caReference?btn('candidates','CRA reference','BookOpen','outline'):''))+
 panel('Rule history',table(['Version','Region','Components','Effective','Status',''],rules.map(e=>[btn('ruleview',e.ref,'','link',e.id),e.data.region,
 h(e.data.components.map(p=>p.type+' '+p.rate+'%').join(' + ')),date(e.day,true)+' – '+(e.data.end?date(e.data.end,true):'Open'),
 ok.includes(e.id)?badge('Approved','green'):badge('Proposed','gold'),btn('ruleview','Inspect','','outline small',e.id)]),
 'No rules yet. Add a dated version from an official source.'))
}
export const ops=[
 ['receive','Receive stock','Cash purchase at total landed cost.','Package'],['consume','Issue stock','Move average cost to cost of goods sold.','Boxes'],
 ['asset','Buy equipment','Record cost, residual value and useful life.','BriefcaseBusiness'],['depreciate','Book depreciation','Post one month of straight-line depreciation.','CalendarDays'],
 ['borrow','Record a loan','Add proceeds and principal owed.','Landmark'],['repay','Repay a loan','Separate principal and interest.','Coins'],
 ['payroll','Payroll journal','Enter approved gross pay and components.','UsersRound'],['remit','Payroll remittance','Clear amounts paid to authorities.','HandCoins'],
 ['budget','Monthly budget','Plan by scenario, account and dimension.','Target']]
function operations(){
 return heading('Operations','Connected schedules and accounting entries · '+S.data.book.currency)+
 (owner()&&!S.data.book.practice?toolbar(btn('advance','Intercompany advance','ArrowLeftRight','outline')+btn('combine','Combined trial balance','Scale','outline')):'')+
 toolbar(['Inventory valuation','Fixed asset register','Loan balances',...(S.data.staffAccess?['Payroll register']:[]),'Budget vs actual'].map(goReport).join(''))+
 (can()?cards(ops.filter(([k])=>S.data.staffAccess||!['payroll','remit'].includes(k)).map(([k,t,d,i])=>['op',t,d,i,k])):'')
}
function insights(){
 const data=S.data
 const sources=data.events.filter(e=>['Invoice','Bill','Expense'].includes(e.kind))
 const signatures=new Map(),flags=[]
 for(const e of sources){
  const d=e.data,key=[e.day,d.contact,e.kind,d.currency,d.gross].join('/')
  const prev=signatures.get(key)
  if(prev)flags.push([badge('Check duplicate','gold'),docLink(prev)+' &nbsp; '+docLink(e),h(d.name)+' · same date and total. Compare both source references.'])
  signatures.set(key,e)
  if(d.currency!==data.book.currency)flags.push([badge('FX review','lilac'),docLink(e),'Confirm rate evidence, sourcing and registration before closing.'])
 }
 const media=new Set(evt('File').map(e=>e.journal))
 const expenses=sources.filter(e=>e.kind==='Expense'&&!media.has(e.journal))
 for(const e of expenses)flags.push([badge('Missing file'),lineLink(e.journal),'Check whether a receipt should be attached.'])
 return panel('Local review assistant',note('These are suggestions from checks on this ledger. Review the evidence before deciding whether to make a correction. No records are changed.')+table(['Check','Source','Suggested review'],flags,'No matches for these checks. This does not certify the accounts.'))
}
import {backlog} from './guard.js'
import {classroom} from './study.js'
import {practiceDesk} from './training.js'
function review(){
 const data=S.data,v=data.stats,tasks=pending(),files=evt('File'),reviewed=evt('Review').map(e=>e.journal)
 const candidates=data.lines.filter(l=>!reviewed.includes(l.journal))
 const unfiled=candidates.filter(l=>!files.some(e=>e.journal===l.journal))
 const stats=[['AR control',v.arDifference],['AP control',v.apDifference],['Sales tax',v.taxDifference],['Input tax',v.inputDifference]]
 return heading('Review',subt(),period()+btn('assistant',S.assistant?'Hide assistant':'Local assistant','Lightbulb','outline')+add('task','Add task'))+recoverNotice()+backlog()+
 (owner()?toolbar(btn('yearclose','Year-end closing','LockKeyhole','outline'),data.book.locked?'Locked through '+data.book.locked:'No locked periods'):'')+
 panel('Control differences',`<div class="checks">${stats.filter(([name])=>name!=='Input tax'||data.book.country==='CA').map(([n,a])=>`<div>${h(n)}${badge(cash(a),a?'red':'green')}</div>`).join('')}</div>`)+
 panel('Open tasks',table(['Due','Task','Assigned to',''],tasks.map(e=>[date(e.day,true),h(e.data.name),h(e.data.owner),can()?btn('complete','Complete','Check','outline small',e.id):'']),'No open tasks.'),
 owner()?btn('lock','Lock period','LockKeyhole','outline small'):'','openTasks')+
 (S.assistant?insights():'')+
 panel('Awaiting independent review',activity(S.filter==='Missing evidence'?unfiled:candidates,Infinity),tabs(['All','Missing evidence'],S.filter,'filter'))
}
function documents(){
 return heading('Documents','Private attachments linked to posted journals.',can()&&S.data.lines.length?add('upload','Attach file'):'')+
 panel('',toolbar(searchBox('Filter by name or category'))+table(['File','Category','Journal','Date','Version',''],
 evt('File').reverse().filter(e=>match(e.data.name,e.data.category)).map(e=>[h(e.data.name),h(e.data.category),lineLink(e.journal),date(e.day,true),e.data.version,btn('download','Download','Download','outline small',e.id)]),'Open a posted entry to attach a PDF, PNG or JPEG.'))
}
function practice(){
 const data=S.data,ls=data.lessons
 if(!data.book.practice)return heading('Practice centre','Your client books stay separate.')+cards([['practice','New practice company','Start a new fictional business with sample invoices, bills and a guided curriculum.','GraduationCap'],['switch','Resume practice','Choose a practice company to continue your lessons.','BookOpen']])
 const item=ls.find(x=>x.id===S.lesson)||ls[0],done=ls.filter(x=>x.passed).length
 const answers=evt('Attempt').filter(x=>x.data.id===item.id)
 const last=answers.at(-1)?.data
 return heading('Practice centre',done+' of '+ls.length+' lessons completed · '+evt('Attempt').length+' attempts',btn('practice','New scenario','Plus','outline')+btn('reset','Reset practice','RotateCcw','outline'))+practiceDesk()+classroom()+
 `<div class="learn">${panel('Your lessons',`<div class="lessons">${ls.map(l=>btn('lesson',l.id+'. '+l.title,l.passed?'CircleCheck':'CircleDashed',l.id===item.id?'on':'',l.id)).join('')}</div>`)}
 ${panel(item.title,`<div class="lesson"><h3>${h(item.question)}</h3>${item.choices.map((x,i)=>btn('answer',x,'','answer',item.id+'-'+(i+1))).join('')}
 ${last?`<div class="feedback ${last.correct?'yes':''}"><strong>${last.correct?'Correct':'Review your answer'}</strong><p>You chose “${h(last.selected)}”. ${last.correct?'':'The answer is “'+h(last.solution)+'”.'}</p><p>${h(last.reason)}</p>
 ${last.correct?btn('lesson','Next lesson','ArrowRight','primary',item.id%ls.length+1):''}</div>`:''}
 <p class="muted">Try the entry in your practice journal. Your answers never post to the ledger.</p>${btn('journal','Open journal','NotebookPen','outline')}</div>`,badge(item.level,'lilac'))}</div>`
}
function settings(){
 const b=S.data.book,u=S.session.user
 return heading('Settings','Portable evaluation build · v0.4.1',btn('switch','Businesses','Building2','outline'))+
 panel('Business profile',`<dl>${Object.entries({name:b.name,country:b.country,region:b.region,currency:b.currency,...b.config,'locked through':b.locked||'No lock'}).map(([k,v])=>`<dt>${h(k.replace('_',' '))}</dt><dd>${h(v||'—')}</dd>`).join('')}</dl>`,owner()?btn('lock','Lock period','LockKeyhole','outline'):'')+
 (owner()?panel('Compare copies',note('Compare this company with a record exported from another copy of the same upgraded file. Includes posted and recorded activity. No entries are imported or merged.')+toolbar(btn('saveIdentity','Export comparison record','Download','outline')+btn('compareIdentity','Compare a record','FileText','outline'),'File ID · '+h(S.data.origin))):'')+
 panel('Company access',table(['Login','Role','Employee files & payroll'],S.data.members.map(m=>[h(m.name),badge(m.role),m.role==='Owner'?'Included':owner()&&['Bookkeeper','Reviewer'].includes(m.role)?btn('staffGrant',m.staffAccess?'Remove access':'Grant access','','outline small',m.id):'—'])),owner()&&!b.practice?btn('member','Manage','UserPlus','outline'):'')+
 panel('My sign-in',toolbar(btn('password','Change passphrase','KeyRound','outline')+(u.protected?badge('Authenticator enabled','green'):btn('mfa','Add authenticator','ShieldCheck','outline'))+btn('logout','Sign out','LogOut','outline')))+
 panel('Regional display',toolbar(`<select id="locale" aria-label="Dates and numbers">${opts([['en-CA','English · Canada'],['fr-CA','Français · Canada'],['en-US','English · United States']],S.locale)}</select>`,'Dates and figures only. Navigation is in English.'))
}
export function page(){
 return ({Overview:overview,Sales:()=>trades(true),Purchases:()=>trades(false),Banking:banking,Cheques:chequePage,Contacts:contacts,Accounting:accounting,Reports:reports,
 'Tax centre':tax,Employees:staffPage,Payroll:staffPage,Operations:operations,Review:review,Documents:documents,Practice:practice,Settings:settings,Help:helpPage})[S.page]()
}
