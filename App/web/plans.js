import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {sourceData} from './find.js'
let draft=null
export function clearDraft(){draft=null}
const schedule=id=>S.data.plans.find(x=>x.id==id)
export function planList(){
 const list=S.data.plans.filter(x=>[x.name,x.frequency,x.kind,x.next,x.start].join(' ').toLowerCase().includes(S.query.toLowerCase()))
 return '<div class="pad">'+note('Save a draft or repeating entry from the review screen of a journal, invoice, bill or expense. Each date needs a separate review and confirmation.')+'</div>'+
 table(['Name','Type','Frequency','Next date','Posted','Skipped',''],list.sort((a,b)=>(a.next||'z').localeCompare(b.next||'z')).map(x=>[btn('planView',x.name,'','link',x.id),h(x.kind),h(x.frequency),x.next?date(x.next,true):badge(x.stopped?'Stopped':'Finished'),x.posted,x.skipped,x.next&&can()?btn('postPlan','Review','','outline small',x.id):'']),'No matching drafts or recurring entries.')
}
export function planPayload(){
 if(!draft)throw Error('Reopen the original preview to save this draft.')
 return draft
}
export function planAction(a,v){
 if(a==='savePlan'){
  const x=S.preview
  if(!x||!['journal','issue'].includes(x.action)||x.order)throw Error('Review a new entry before saving the draft.')
  draft=x;S.preview=null
  form('savePlan','Save draft or repeating entry',full(note('Save the reviewed inputs without posting. Choose Once for a draft. Future entries always require review.'))+
    full(input('name','Unique schedule name',x.memo.slice(0,90)))+select('frequency','Frequency',x.kind==='Opening'?['Once']:['Once','Weekly','Biweekly','Monthly','Quarterly','Yearly'])+
    input('end','Last date, optional','','date','data-opt')+full(note('First date · '+date(x.day,true)+'. Repeating entries keep the amounts, accounts, rates and tax treatment. If those change, stop and replace the schedule.')),'Save without posting')
  return true
 }
 if(!['planView','postPlan','skipPlan','stopPlan'].includes(a))return false
 const plan=schedule(v),e=eventBy(v),src=e.data.payload
 const related=evt('Template action').filter(x=>x.parent===e.id).reverse()
 const button=(act,text,primary=false)=>btn(act,text,'',primary?'primary':'outline',v)
 const next=plan.next
 if(a==='planView'){
  modal(plan.name,`<p>${h(plan.kind+' · '+plan.frequency)} · ${next?'Next '+date(next,true):plan.stopped?'Stopped':'Finished'}</p>${sourceData(src)}
  ${related.length?table(['Occurrence','Status','Reason or journal'],related.map(x=>[date(x.day,true),h(x.data.status),x.journal?lineLink(x.journal):h(x.data.note)])):''}
  <footer>${next&&can()?button('stopPlan','Stop')+(plan.frequency==='Once'?'':button('skipPlan','Skip date'))+button('postPlan','Review entry',true):''}${btn('section','All schedules','','outline','Accounting/Drafts & recurring')}</footer>`,true)
 }else{
  const post=a==='postPlan',label=post?'Review entry':a==='skipPlan'?'Skip date':'Stop schedule'
  form(a,label+' · '+plan.name,hidden('id',v)+hidden('occurrence',next)+full(note(plan.kind+' · '+date(next,true)+' · '+src.memo))+
   (post?(src.action==='issue'?full(input('ref','New document reference',plan.posted||plan.skipped?'':src.ref)):'')+full(note('Verify all saved terms including rates and tax. Stop and replace the schedule if terms changed.'))+full(sourceData(src)):full(input('note','Reason'))+full(note('This decision is recorded without a journal. A stopped schedule cannot be restarted.'))),label,post)
 }
 return true
}

