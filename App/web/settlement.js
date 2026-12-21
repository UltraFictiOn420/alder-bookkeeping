import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

let lookup=null
function book(){
 if(lookup?.source===S.data)return lookup
 const docs=new Map(S.data.documents.map(x=>[String(x.id),x])),activity=new Map()
 for(const x of S.data.events){
  if(!['Payment','Credit','Move in','Move out','Credit applied'].includes(x.kind))continue
  const key=String(x.parent)
  if(!activity.has(key))activity.set(key,[])
  activity.get(key).push(x)
 }
 lookup={source:S.data,docs,activity}
 return lookup
}
const activity=id=>book().activity.get(String(id))||[]
export function eligible(id,through=S.end,allowPaidBill=false){
 const d=book().docs.get(String(id))
 return can()&&d&&d.day<=S.end&&d.day<=through&&d.kind!=='Expense'&&(d.open>0||allowPaidBill&&d.kind==='Bill'&&d.open===0&&senior())&&!activity(id).some(x=>x.day>through||x.day>S.end)
}
export function laterButton(id,through=S.end){
 const events=activity(id).filter(x=>x.day>through||x.day>S.end)
 if(!events.length)return ''
 const word=events.length>1?'activity':events[0].kind.toLowerCase()
 return btn('laterActivity','View later '+word,'','outline small',id)+'<br><small>'+date(events[0].day,true)+'</small>'
}
export function tradeAction(e,sale){
 if(!e.open)return lineLink(e.journal)
 return laterButton(e.id)||(eligible(e.id)?btn('settle',sale?'Receive':'Pay','','outline small',e.id):lineLink(e.journal))
}
export function laterActivity(id){
 const e=eventBy(id),all=activity(id),balance=BigInt(e.data.gross)-totals(all,x=>x.data.original)
 const currency=e.data.currency
 modal('Payment history · '+e.ref,note('Outstanding after all recorded activity · '+cash(balance,currency)+' '+currency+'. Change the report date to include later payments before recording more.')+
 table(['Date','Type','Reference','#Amount','Journal'],all.map(x=>[date(x.day,true),h(x.kind),h(x.ref),cash(x.data.original,currency),lineLink(x.journal)]))+
 '<footer>'+btn('document','View document','','outline',id)+btn('period','Change report dates','CalendarDays','primary')+'</footer>',true)
}
// Ask the same supplier/reference check that the final posting uses. Changes in
// another session can introduce a conflict after the form was opened.
export async function duplicateBill(el,p){
 if(!['Bill','Expense'].includes(p.kind))return false
 const {matches}=await api('purchaseReview',{kind:p.kind,contact:p.contact,ref:p.ref})
 const ids=matches.map(x=>x.id).join(',')
 const hard=matches.some(x=>x.blocked)
 const previous=$('#billConflict',el)
 if(!matches.length){
  previous?.remove()
  for(const k of ['distinct','distinctFrom','distinctReason','reviewedPurchases'])delete p[k]
  return false
 }
 if(!hard&&p.distinct==='yes'&&p.reviewedPurchases===ids&&p.distinctReason?.trim())return false
 if(previous&&p.reviewedPurchases===ids){
  $('#dialog').scrollTop=0
  if(!hard){
   const missing=p.distinct==='yes'?'distinctReason':'distinct'
   $('[name='+missing+']',previous)?.focus()
   error(Error(missing==='distinct'?'Confirm this is a separate purchase or attach the receipt instead.':'Enter a reason for recording a second purchase.'))
  }else previous.focus()
  return true
 }
 previous?.remove()
 const cards=matches.map(x=>`<div class="priorPurchase">
 <div class="spread"><strong>${h(x.kind)} ${h(x.ref)} · J${x.journal}</strong><b>${cash(x.amount,x.currency)} ${h(x.currency)}</b></div>
 <p>${h(x.supplier)} · ${date(x.day,true)} · ${x.kind==='Expense'?'Paid expense':x.due?'Outstanding '+cash(x.due,x.currency):'Settled'}<br>${h(x.memo)}</p>
 ${p.order?'':`<div class="row">${btn('attachPurchase','Attach receipt instead','Paperclip','primary small',x.id)}${btn('openBill','Save draft and view document','','outline small',x.id)}</div>`}
 </div>`).join('')
 el.insertAdjacentHTML('afterbegin',`<section id="billConflict" class="purchaseCheck" role="alert" tabindex="-1">
 <h3>Check the supplier reference</h3><p>${hard?'This document number already exists. You cannot post it twice.':'These references match when spacing, punctuation and case are ignored. Compare the records before posting.'}</p>
 ${cards}${hidden('reviewedPurchases',ids)}
 <p class="caption">${p.order?'Close the conversion to view the purchase. The order remains open.':'Attaching a receipt saves this draft first. No new expense or payment will be posted.'}</p>
 ${hard?'':`${hidden('distinctFrom',matches[0].id)}<label class="check"><input type="checkbox" name="distinct" value="yes">I checked these records. This is a separate purchase.</label>
 ${input('distinctReason','Reason for keeping both','','text','data-opt maxlength="210"')}`}
 </section>`)
 $('#billConflict').focus()
 $('#dialog').scrollTop=0
 return true
}

export function receiptForm(id,work){
 const e=eventBy(id)
 if(!e||!['Bill','Expense'].includes(e.kind))throw Error('Reopen the purchase before attaching evidence.')
 const d=e.data
 const last=e.kind==='Expense'?0n:BigInt(d.gross)-totals(activity(id),x=>x.data.original)
 form('purchaseReceipt','Attach receipt to '+e.kind.toLowerCase()+' '+e.ref,
  hidden('id',e.id)+(work?hidden('workId',work.workId)+hidden('workRevision',work.workRevision):'')+
  full(`<div class="priorPurchase"><div class="spread"><b>${h(d.name)}</b><strong>${cash(d.gross,d.currency)} ${h(d.currency)}</strong></div>
  <p>J${e.journal} · ${date(e.day,true)} · ${e.kind==='Expense'?'Paid expense':last?'Still due '+cash(last,d.currency):'Settled'}<br>${h(d.memo)}</p></div>`)+
  full(note('This only adds evidence. Cash, costs and supplier balances stay the same.'+(work?' The draft stays in Purchases if you cancel or the upload fails.':'')))+
  full('<label>Receipt · PDF, JPEG or PNG up to 4 MiB<input id="evidence" type="file" required accept=".pdf,.jpg,.jpeg,.png"></label>')+
  full(`<label class="check"><input type="checkbox" name="confirmed" value="yes" required>${work?'This is the same purchase. Attach the receipt and close this draft.':'I checked the supplier and document. This receipt belongs here.'}</label>`),
  work?'Attach and close draft':'Attach receipt')
}
