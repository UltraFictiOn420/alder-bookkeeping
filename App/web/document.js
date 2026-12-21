import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {eligible,laterButton} from './settlement.js'
export function documentView(key){
 const [id,internal,current]=String(key).split('|'),e=eventBy(id),d=e.data,b=S.data.book
 const external=!d.opening&&e.kind==='Invoice'&&internal!=='1',expense=e.kind==='Expense'
 const cutoff=current==='1'?iso():S.end
 const through=cutoff<e.day?e.day:cutoff
 const allRelated=S.data.events.filter(x=>x.parent==id&&['Payment','Credit','Move in','Move out','Credit applied'].includes(x.kind))
 const related=allRelated.filter(x=>x.day<=through).sort((a,b)=>a.day.localeCompare(b.day)||a.id-b.id)
 const open=expense?0n:BigInt(d.gross)-totals(related,x=>x.data.original)
 const cur=x=>cash(x,d.currency),title=e.kind+' '+e.ref
 const purchase=['Bill','Expense'].includes(e.kind)
 const attachments=purchase?evt('File').filter(f=>f.journal===e.journal):[]
 const decision=d.distinctPurchase
 const original=decision?eventBy(decision.source):null
 const linked=purchase?evt('Bill').concat(evt('Expense')).filter(x=>x.data.distinctPurchase?.reviewed?.includes(e.id)||x.data.distinctPurchase?.source===e.id):[]
 const change=(label,inside,now)=>btn('document',label,'','outline small',[id,+inside,+now].join('|'))
 const tools=`<div class="spread noPrint docTools">${badge(external?'Customer copy':'Internal copy',external?'green':'gold')}
 ${!d.opening&&e.kind==='Invoice'?change(external?'Internal copy':'Customer copy',external,current==='1'):''}
 ${iso()!==S.end?change(current==='1'?'Use report date':'As of today',!external,current!=='1'):''}</div>`
 const lines=(d.items||[]).map(x=>`<tr><td>${h(x.item)}</td><td>${minor(x.qty)}</td><td>${cur(x.price)}</td><td>${minor(x.discount)}%</td><td>${cur(x.net)}</td></tr>`).join('')
 const row=(label,value,style='')=>`<tr class="${style}"><td colspan="4">${label}</td><td>${cur(value)}</td></tr>`
 const sameBalance=eligible(id,through,true)
 const supplierRoom=e.kind==='Bill'&&senior()&&BigInt(d.gross)>totals(S.data.events.filter(x=>x.parent==id&&['Credit','Supplier credit'].includes(x.kind)),x=>x.data.original)
 const history=related.map(x=>row(date(x.day,true)+' · '+h(x.kind)+(external?'':' '+lineLink(x.journal)),-BigInt(x.data.original))).join('')
 modal(title,tools+(cutoff<e.day?'<div class="noPrint">'+note('Issued after the selected date. Showing the balance on the issue date.')+'</div>':'')+
 `<div class="paper docSheet"><div class="scroll"><table class="docFrame">
 <thead><tr><th colspan="5"><div class="spread"><strong>${h(b.name)}</strong><strong>${h(title)}</strong></div>
 <div class="spread"><span>${d.opening?'IMPORTED OPEN ITEM · ':external?'':'INTERNAL COPY · '}${h(d.currency)}</span><span>As of ${date(through,true)}</span></div></th></tr>
 ${lines?'<tr><th>Description</th><th>Quantity</th><th>Price</th><th>Discount</th><th>Amount</th></tr>':''}</thead>
 <tbody><tr><td colspan="5"><div class="spread"><div><b>${h(d.name)}</b><br>${h(d.address??eventBy(d.contact)?.data.address).replaceAll('\n','<br>')}</div>
 <div>Issued ${date(d.issued||e.day,true)}${expense?'':'<br>Due '+date(d.due,true)}</div></div><p>${h(d.memo)}</p></td></tr>
 ${lines}${d.opening?'':row('Subtotal',d.net)}${d.treatment.parts.map(x=>row(h(x.type+' '+x.rate+'%'),x.amount)).join('')}
 ${row(d.opening?'Opening amount outstanding · '+date(e.day,true):'Total at issue',d.gross,'sumLine')}${history}${expense?'':row('Outstanding',open,'dueLine')}
 ${external?'':`<tr><td colspan="5">${lineLink(e.journal)} · ${h(d.treatment.treatment)} · ${h(d.treatment.evidence)}
 ${d.currency!==b.currency?`<p>Functional value ${cash(d.carrying)} ${b.currency} at ${h(d.rate)} · ${h(d.quote)}</p>`:''}</td></tr>`}
 </tbody></table></div></div>
 ${purchase?`<section class="evidencePanel noPrint"><div class="spread"><h3>Purchase evidence</h3>${can()?btn('purchaseReceipt','Attach receipt','Paperclip','outline small',e.id):''}</div>
 ${attachments.length?attachments.map(f=>btn('download',f.data.name+' · v'+f.data.version,'Paperclip','link',f.id)).join(''):'<p class="caption">No files attached to J'+e.journal+'.</p>'}
 ${original?'<p>Separate purchase from '+docLink(original)+' · '+h(decision.reason)+'</p>':''}
 ${linked.map(x=>'<p>Reviewed separately · '+docLink(x)+' · '+h(x.data.distinctPurchase.reason)+'</p>').join('')}</section>`:''}
 ${can()&&!sameBalance&&open>0n?'<div class="noPrint">'+note('Check later activity and select the latest report date before recording a payment.')+'</div>':''}
 <footer>${['Expense','Bill'].includes(e.kind)?btn('go','Cheques','Printer','outline','Cheques'):''}${d.order?btn('orderView','Source order','','outline',d.order):''}${btn('print','Print / PDF','Printer','outline')}${can()&&sameBalance&&!d.opening&&!expense&&(open>0n||supplierRoom)?btn('credit',open>0n?'Credit note':'Supplier credit','','outline',id):''}
 ${senior()&&!expense?btn('adjustTrade','Correct allocation','','outline',id):''}${laterButton(id,through)}${can()&&open>0n&&sameBalance?btn('settle',e.kind==='Invoice'?'Receive payment':'Record payment','Plus','primary',id):''}</footer>`,true)
}
