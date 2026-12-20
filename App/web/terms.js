import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {current} from './commerce.js'
export function dates(el){
 const f=el.elements
 if(!f.due)return
 const row=eventBy(f.contact.value),terms=row?current(row).data.terms||'':''
 const match=terms.match(/^\s*(?:net\s*)?(\d{1,3})(?:\s*(?:calendar\s*)?days?)?\s*$/i)
 const days=match?Number(match[1]):/^(due on receipt|on receipt|cash|cod)$/i.test(terms.trim())?0:30
 const manual=f.dueMode.value==='manual'
 if(!manual&&f.day.value){
  const issue=new Date(f.day.value+'T12:00:00')
  issue.setDate(issue.getDate()+days)
  f.due.value=iso(issue)
 }
 $('#termLabel',el).textContent=manual?'Manual due date':days+' days from issue'+(days===30&&!match?' · default':'')
 $('#restoreTerms',el).hidden=!manual
}
export function setupDates(el){
 if(!el.elements.due)return
 el.elements.due.closest('label').insertAdjacentHTML('afterend',full(`<div class="termBox">${hidden('dueMode','terms')}<span id="termLabel"></span>
 <button class="btn link" type="button" id="restoreTerms">Reset to terms</button></div>`))
 for(const key of ['day','contact','due']){
  for(const event of ['input','change'])el.elements[key].addEventListener(event,()=>{
   if(key==='due')el.elements.dueMode.value='manual'
   dates(el)
  })
 }
 $('#restoreTerms',el).onclick=()=>{el.elements.dueMode.value='terms';el.dataset.changed='yes';dates(el)}
 dates(el)
}

