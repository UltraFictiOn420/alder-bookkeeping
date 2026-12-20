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
 const x=await api('closeReview',{day:p.day}),a=p.mode,year=a==='yearclose'
 const details=header(x.blocked?'Resolve these items before closing':'No pending time or unmatched bank rows',
  x.blocked?'This cutoff would prevent further work. Open the item below, resolve it and check again.':'Check unreviewed journals and open tasks before proceeding. Alder checks again when you confirm.',x.blocked)+
 `<div class="cutStats">${stat(x.timeCount,'Pending time')+stat(x.bankCount,'Bank rows')+stat(x.tasks.length,'Open tasks')+stat(x.reviews.reduce((s,r)=>s+r.n,0),'Unreviewed journals')}</div>`+
 (x.timeCount?'<h3>Payroll review required</h3>'+(x.time.length?table(['Employee','Work date','#Hours','Responsible',''],x.time.map(t=>[h(t.employee),date(t.day,true),minor(t.hours),'Payroll reviewer',small(t.locked?'recoverTime':'timeDecision',t.locked?'Recover time':'Review hours',t.id)])):note('Ask an authorized payroll reviewer to resolve these hours.')):'')+
 (x.bankCount?'<h3>Statement matching required</h3><p>Match in Banking. Ask an owner or reviewer to investigate held or duplicate rows.</p>'+table(['Account','Date','Reference','#Amount',''],x.bank.map(r=>[h(r.bank),date(r.day,true),h(r.ref),cash(r.amount),small('goBank','Open statement',r.bank)])):'')+
 (x.tasks.length?'<h3>Open tasks</h3>'+table(['Due','Task','Owner'],x.tasks.map(t=>[date(t.day,true),h(t.name),h(t.owner||'Unassigned')])):'')+
 (x.reviews.length?'<details class="folder"><summary>Unreviewed journals by author</summary>'+table(['Author','#Journals'],x.reviews.map(r=>[h(r.author),r.n]))+'</details>':'')
 const title=(year?'Year-end':'Lock review')+' · '+date(x.cutoff,true)
 const other=small('changeCutoff','Change date',a+'|'+x.cutoff)
 if(x.blocked)return modal(title,details+'<footer>'+other+btn('close','Return to books','','primary')+'</footer>',true)
 const word=year?'CLOSE':'LOCK'
 form(a,title,hidden('day',x.cutoff)+full(details)+full(other)+full(note((year?'This transfers income and expenses to retained earnings and locks':'This permanently locks')+' all dates through '+x.cutoff+'. Save a verified backup first.'))+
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
 if(t.day<=S.data.book.locked)return t.status==='Pending'?(senior()?small('recoverTime','Recover time',t.id):badge('Ask reviewer','gold')):''
 return t.status==='Pending'?small('timeDecision','Review',t.id):t.status==='Approved'?small('withdrawTime','Withdraw',t.id):''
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

