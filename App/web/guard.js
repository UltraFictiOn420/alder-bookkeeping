import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

const small=(a,label,v,ic='')=>btn(a,label,ic,'outline small',v)
const check=msg=>full(`<label class="check"><input type="checkbox" name="confirmed" value="yes" required>${h(msg)}</label>`)
const stat=(n,label)=>`<div class="cutStat"><b>${n}</b><span>${label}</span></div>`
function header(title,message,blocked=false){
 return `<div class="cutBanner ${blocked?'warn':''}">${icon(blocked?'Clock3':'Check',22)}<div><b>${h(title)}</b><p>${h(message)}</p></div></div>`
}
export function closeForm(a,day=''){
 const fiscal=a==='yearclose'
 form('reviewCutoff',fiscal?'Review the fiscal year-end':'Review a period lock',
 hidden('mode',a)+full(note(fiscal?'Review time, statements and open work before transferring earnings to retained earnings. The year-end lock is permanent.':'Review outstanding items before a permanent cutoff. This step does not post or lock anything.'))+
 full(input('day',fiscal?'Last day of the fiscal year':'Lock through',day||(fiscal?'':S.end),'date')),'Review cutoff')
}
export async function inspectClose(p){
 const x=await api('closeReview',{day:p.day,mode:p.mode}),a=p.mode,year=a==='yearclose'
 const details=header(x.blocked?'Resolve these items before closing':'No pending time or unmatched bank rows',
  x.blocked?'This cutoff would prevent further work. Open the item below, resolve it and check again.':'Check unreviewed journals and open tasks before proceeding. Alder checks again when you confirm.',x.blocked)+
 `<div class="cutStats">${stat(x.timeCount,'Pending time')+stat(x.bankCount,'Bank rows')+stat(x.tasks.length,'Open tasks')+stat(x.reviews.reduce((s,r)=>s+r.n,0),'Unreviewed journals')}</div>`+
 (x.timeCount?'<h3>Payroll review required</h3>'+(x.time.length?table(['Employee','Work date','#Hours','Responsible',''],x.time.map(t=>[h(t.employee),date(t.day,true),minor(t.hours),'Payroll reviewer',small(t.locked?'recoverTime':'timeDecision',t.locked?'Recover time':'Review hours',t.id)])):note('Ask an authorized payroll reviewer to resolve these hours.')):'')+
 (x.bankCount?'<h3>Statement matching required</h3><p>Match in Banking. Ask an owner or reviewer to investigate held or duplicate rows.</p>'+table(['Account','Date','Reference','#Amount',''],x.bank.map(r=>[h(r.bank),date(r.day,true),h(r.ref),cash(r.amount),small('goBank','Open statement',r.bank)])):'')+
 (x.taxAlerts?.length?'<h3>Excess tax settlement</h3>'+table(['Date','#Payable','#Recoverable'],x.taxAlerts.map(r=>[date(r.day,true),cash(r.payable),cash(r.recovery)]))+note('Review the affected remittances in Tax controls before closing.'):'')+
 extraReview(x)+
 (x.recent?.length?'<details class="folder" open><summary>Latest entries through cutoff · '+x.journalCount+' total</summary>'+
 table(['Journal','Type','Date','#Debits'],x.recent.map(r=>['J'+r.id,h(r.kind),date(r.day,true),cash(r.amount)]))+'</details>':'')+
 (x.tasks.length?'<h3>Open tasks</h3>'+table(['Due','Task','Owner'],x.tasks.map(t=>[date(t.day,true),h(t.name),h(t.owner||'Unassigned')])):'')+
 (x.reviews.length?'<details class="folder"><summary>Unreviewed journals by author</summary>'+table(['Author','#Journals'],x.reviews.map(r=>[h(r.author),r.n]))+'</details>':'')
 const title=(year?'Year-end':'Lock review')+' · '+date(x.cutoff,true)
 const other=small('changeCutoff','Change date',a+'|'+x.cutoff)
 if(x.blocked)return modal(title,details+'<footer>'+other+btn('close','Return to books','','primary')+'</footer>',true)
 const word=year?'CLOSE':'LOCK'
 form(a,title,hidden('day',x.cutoff)+hidden('reviewKey',x.reviewKey)+hidden('lastJournal',x.lastJournal)+full(details)+full(other)+full(note((year?'This transfers income and expenses to retained earnings and locks':'This permanently locks')+' all dates through '+x.cutoff+'. Save a verified backup first.'))+
 full(input('confirm','Type '+word+' to confirm','','text','autocomplete="off"')),year?'Preview closing journal':'Lock through '+x.cutoff,true)
}
export function recoverNotice(){
 const count=S.data.timeRows.filter(t=>t.status==='Pending'&&t.day<=S.data.book.locked).length
 const held=S.data.bankOpen.filter(r=>r.held)
 if(!count&&!held.length)return ''
 return `<div class="repairBox">${header('Work needs review','The original period stays locked. Resolve only the affected records with a reason.',true)}
 <div class="row">${count?small('section','Locked time · '+count,'Employees/Timesheets'):''}${held.length?small('goBank','Held bank rows · '+held.length,held[0].bank):''}</div></div>`
}
export function timeAction(t){
 if(t.status==='Approved'&&senior())return small('correctTime','Correct',t.id)+(t.day>S.data.book.locked?small('withdrawTime','Withdraw',t.id):'')
 if(t.day<=S.data.book.locked)return t.status==='Pending'?(senior()?small('recoverTime','Recover time',t.id):badge('Ask reviewer','gold')):''
 return t.status==='Pending'?small('timeDecision','Review',t.id):t.status==='Approved'?small('withdrawTime','Withdraw',t.id):''
}
export function fixShift(id){
 const row=S.data.timeRows.find(x=>x.id==id)
 if(!row)throw Error('Reopen Employees to refresh this shift.')
 const p=S.data.staff.find(x=>x.id===row.staff)
 form('correctTime','Correct approved hours',hidden('id',id)+hidden('version',row.correction||0)+
 full(note(p.code+' · '+p.first+' '+p.last+' · '+date(row.day,true)+'. Original hours and approval stay in history. This replaces the hours payable once, without posting wages.'))+
 full(table(['Regular','Overtime','Vacation','Sick'],[[row.regular,row.overtime,row.vacation,row.sick].map(minor)]))+
 ['regular','overtime','vacation','sick'].map(k=>amt('Revised '+k,k,minor(row[k]))).join('')+
 full(input('day','Date of correction in an open period',iso(),'date'))+full(input('reason','Reason and evidence'))+
 check('I verified the revised hours and approve this correction.'),'Record correction')
}
export function chargeSheet(key){
 const [id,through]=key.split('|')
 const due=S.data.charges.filter(r=>r.id==id&&r.due<=through)
 if(!due.length)throw Error('Reopen Review to refresh the schedule.')
 const a=due[0],locked=due.some(r=>r.locked)
 let when=through
 if(locked){
  const d=new Date(S.data.book.locked+'T12:00:00')
  d.setDate(d.getDate()+1);when=iso(d)
 }
 const items=due.filter(x=>!locked||x.locked)
 form('scheduleCharges','Review depreciation · '+a.name,hidden('id',id)+hidden('through',items.at(-1).due)+hidden('index',a.index)+
 full(table(['Month end','Treatment','#Charge'],items.map(r=>[date(r.due,true),r.locked?'Catch up in open month':'Post at month end',cash(r.amount)])))+
 full(note('Total '+cash(totals(items,x=>x.amount))+'. Debit 5600 and credit 1590. '+(locked?'The original period stays locked. Review the remaining open months after this step.':'Each charge posts on its own due date.')))+
 (locked?full(input('day','Catch-up posting date',when,'date')):hidden('day',through))+
 full(input('reason','Schedule reference and reason'))+check('I verified the dates and amounts and approve these postings.'),'Post reviewed charges',true)
}
export function backlog(){
 const dup=S.data.duplicateBills,due=S.data.charges
 return (dup.length?panel('Duplicate bills in this copy',note('Keep both backups. Compare the supplier documents before continuing. The close is blocked until the duplicate is resolved.')+table(['Supplier','Reference','First','Second'],dup.map(r=>[h(r.supplier),h(r.ref),docLink(eventBy(r.first)),docLink(eventBy(r.other))]))):'')+
 (due.length?panel('Depreciation due',chargeTable(due)):'')
}
function chargeTable(items){
 const map=new Map()
 for(const x of items)map.set(x.id,[...(map.get(x.id)||[]),x])
 return table(['Asset','First month','Months','#Due',''],[...map.values()].map(group=>{
  const a=group[0]
  return [h(a.ref)+' · '+h(a.name),date(a.due,true),group.length,cash(totals(group,x=>x.amount)),senior()?small('chargeSheet',a.locked?'Catch up':'Review charges',a.id+'|'+group.at(-1).due):badge('Ask reviewer','gold')]
 }))
}
function extraReview(x){
 return (x.priorYear?'<h3>Close the earlier fiscal year first</h3>'+table(['Through','#Earnings',''],x.years.map(y=>[date(y.end,true),cash(y.amount),y.end===x.priorYear?small('changeCutoff','Review year','yearclose|'+y.end):''])):'')+
 (x.duplicates.length?note('This copy contains duplicate supplier bills. Compare the documents in Review. Retain the unmodified backup.'):'')+
 (x.charges.length?'<h3>Depreciation still due</h3>'+chargeTable(x.charges):'')+
 (x.deficitCount?'<h3>Approved leave needs funding</h3>'+table(['Employee','Bank','#Hours','#Available',''],x.deficits.map(r=>[h(r.employee),h(r.bank),minor(r.needed),minor(r.available),senior()?r.ids.map(i=>small('correctTime','Review shift '+i,i)).join(''):'Refer to reviewer']))+note('Review the leave type or authorize a dated advance from a scheduled award in Employees.'):'')+
 (x.approved.length?'<details class="folder"><summary>Approved unpaid shifts · '+x.approved.length+'</summary>'+table(['Employee','Date','#Hours',''],x.approved.map(t=>[h(t.code),date(t.day,true),minor(t.hours),senior()?small('correctTime','Correct',t.id):'']))+'</details>':'')+
 (x.plans.length?'<h3>Recurring work due</h3>'+table(['Plan','Next','Action'],x.plans.map(r=>[h(r.name),date(r.next,true),small('section','Post or skip with reason','Accounting/Drafts & recurring')])):'')+
 (x.drafts.length?note('Your private drafts through this date · '+x.drafts.length+'. Review separately. No draft amounts are posted.'):'')+
 '<p class="caption">'+x.journalCount+' posted journals through this cutoff · Confirmation checks this exact review again.</p>'
}

export function recoverTime(id){
 const t=S.data.timeRows.find(t=>t.id==id),p=S.data.staff.find(p=>p.id===t.staff)
 form('recoverTime','Recover locked time',hidden('id',id)+full(header(p.code+' · '+p.first+' '+p.last+' · '+date(t.day,true),'Resolve pending hours only. The lock stays in place and pay must post in an open period.',true))+
 full(table(['Regular','Overtime','Vacation','Sick'],[[t.regular,t.overtime,t.vacation,t.sick].map(minor)]))+
 full(select('decision','Decision',[['','Review hours first'],'Approved','Rejected']))+full(input('note','Recovery reason','','text','maxlength="220"'))+check('I verified this time record and authorize recording this decision in the audit history.'),'Record decision')
}
export function reviewBank(id){
 const r=S.data.bankOpen.find(x=>x.id==id)
 const options=[['','Choose a resolution']]
 if(r.excluded||r.carried)options.push(['restore','Undo this decision and review again'])
 else{
  if(r.held)options.push(['carry','Timing difference · match on a later statement'])
  options.push(['exclude','Exclude a verified duplicate or non-statement row'])
 }
 form('bankReview','Review statement row',hidden('id',r.id)+hidden('version',r.version)+
 full(header(r.ref+' · '+cash(r.amount),r.day+' · '+r.memo,true))+
 full(note((r.late?'The last statement ends '+r.statement+'. ':'')+(r.locked?'The ledger is locked through '+S.data.book.locked+'. ':'')+'Keep a disputed row on hold until verified. These choices do not post cash or rewrite earlier statements.'))+
 (r.reason?full(note('Previous reason · '+r.reason)):'')+full(select('decision','Decision',options))+full(input('reason','Reason and supporting reference','','text','maxlength="240"'))+
 check('I checked the original statement and approve this recorded decision.'),'Record decision')
}
export function bankIssues(key){
 const items=S.data.bankOpen.filter(x=>x.bank===key),held=items.filter(x=>x.held),decided=items.filter(x=>x.excluded||x.carried)
 if(!held.length&&!decided.length)return ''
 const resolve=items=>table(['Date','Reference','Status','#Amount',''],items.map(r=>[date(r.day,true),h(r.ref)+'<br><small>'+h(r.memo)+'</small>',
  badge(r.excluded?'Excluded':r.carried?'Timing approved':r.late?'Earlier statement':'Locked','gold')+(r.reason?'<br><small>'+h(r.reason)+'</small>':''),cash(r.amount),
  senior()?small('bankReview',r.reason?'Review decision':'Resolve',r.id):'Ask a reviewer']))
 const recoverable=held.some(x=>x.locked&&!x.late)
 return panel('Statement exceptions',(held.length?'<div class="pad">'+header(held.length+' on hold','Check earlier or locked dates. A reviewer can record a timing difference or exclude an invalid row with a reason. Disputed rows can remain here.',true)+'</div>'+resolve(held):'')+
 (decided.length?'<details class="folder"><summary>Recorded decisions · '+decided.length+'</summary>'+resolve(decided)+'</details>':''),recoverable&&senior()?small('toggleRecovery',S.bankRecovery?'Normal matching':'Recover locked statement',key):'')
}
export function recoveryForm(){
 return full(note('Match existing ledger lines only, up to the locked date. The statement must follow the last completed one. No journal or lock will change.'))+
 full(input('reason','Reason for recovery','','text','maxlength="240"'))+check('I verified the statement and these locked rows against the original entries.')
}
export function advanceButton(e){
 if(!senior()||e.data.hours<=0||e.data.awardId||e.day<=eventBy(e.parent).data.hire||e.day<=S.data.book.locked)return ''
 const used=evt('Leave change').filter(x=>x.data.awardId===e.id&&x.data.hours>0).reduce((v,x)=>v+x.data.hours,0)
 return used<e.data.hours?small('advanceLeave','Advance',e.id):''
}
export function advanceForm(id){
 const e=eventBy(id),p=S.data.staff.find(x=>x.id===e.parent)
 const used=evt('Leave change').filter(x=>x.data.awardId===e.id&&x.data.hours>0).reduce((v,x)=>v+x.data.hours,0)
 form('advanceLeave','Authorize an advance',hidden('id',e.id)+full(note(p.code+' · '+minor(e.data.hours-used)+' '+e.data.bank+' hours remain available from '+e.day+'. Moving hours earlier creates an equal offset on the original award date.'))+
 input('day','Available from','','date')+amt('Hours to move','hours')+full(input('note','Approval reason','','text','maxlength="210"'))+check('I verified the leave policy and approve moving these hours.'),'Approve advance')
}
export function leaveBreakdown(d){
 if(!d.leaveReview)return ''
 return '<h3>Leave in hours · '+h(d.leaveReview.vacation.asOf)+'</h3>'+table(['Bank','#Before run','#Earned','#Used','#After run','#Later net changes'],['vacation','sick'].map(k=>[k==='sick'?'Sick':'Vacation',...[d.leaveReview[k].available,d[k+'Credit'],d[k],d.leaveReview[k].after,d.leaveReview[k].scheduled].map(minor)]))
}
