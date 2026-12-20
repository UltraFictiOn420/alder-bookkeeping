import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

let lookup=null
function book(){
 if(lookup?.source===S.data)return lookup
 const docs=new Map(S.data.documents.map(x=>[String(x.id),x])),activity=new Map()
 for(const x of S.data.events){
  if(!['Credit','Payment'].includes(x.kind))continue
  const key=String(x.parent)
  if(!activity.has(key))activity.set(key,[])
  activity.get(key).push(x)
 }
 lookup={source:S.data,docs,activity}
 return lookup
}
const activity=id=>book().activity.get(String(id))||[]
export function eligible(id,through=S.end){
 const d=book().docs.get(String(id))
 return can()&&d&&d.kind!=='Expense'&&d.open>0&&!activity(id).some(x=>x.day>through||x.day>S.end)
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
export function duplicateBill(el,p){
 $('#billConflict')?.remove()
 if(p.kind!=='Bill')return false
 const bill=evt('Bill').find(x=>x.data.contact==p.contact&&x.ref.toLowerCase()===p.ref.trim().toLowerCase())
 if(!bill)return false
 const body=`<section id="billConflict" class="cutBanner warn" role="alert">${icon('Info')}<div>
 <b>Bill ${h(bill.ref)} already exists for ${h(bill.data.name)}</b>
 <p>${date(bill.day,true)} · ${cash(bill.data.gross,bill.data.currency)} · ${h(bill.data.memo)}</p>
 ${p.order?'<p>Close this conversion to view the existing bill in Purchases. The order remains open.</p>':btn('openBill','Save my draft and open existing bill','FileText','outline small',bill.id)}</div></section>`
 el.insertAdjacentHTML('afterbegin',body)
 $('#dialog').scrollTop=0
 return true
}

