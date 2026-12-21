import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

export const current=x=>evt('Contact update').filter(y=>y.parent==x.id).sort((a,b)=>b.id-a.id)[0]||x
const itemAccount=sale=>acList(a=>a.kind===(sale?'Revenue':'Expense')&&!a.control)
const newBtn=(a,t,v='')=>can()?btn(a,t,'Plus','outline',v):''
const orderStatus=e=>evt('Order closed').find(x=>x.parent===e.id)?.data||{status:e.data.kind==='Quote'&&e.data.expires<iso()?'Expired':'Open'}
const field=(k,l,v='')=>input(k,l,v,'text','data-opt maxlength="180"')
const dateIn=n=>{const d=new Date();d.setDate(d.getDate()+n);return iso(d)}
export function itemRow(sale,x){
 return `<div class="itemrow"><div class="itemname">${input('item','Description',x?.item||'','text','maxlength="150"')}${select('code','Account',itemAccount(sale),x?.code||(sale?'4100':'5100'))}</div>
 <div class="itemnums">${amt('Quantity','qty',x?minor(x.qty):'1')+amt('Unit price','price',x?minor(x.price):'')+amt('Discount %','discount',x?minor(x.discount):'0',true)}<output>—</output>${square('deleteItem','X','Remove item')}</div></div>`
}
const controls=(sale,items)=>`<div class="spread"><h3>Line items</h3>${btn('addItem','Add item','Plus','outline small')}</div><div id="items" data-sale="${sale}">${(items?.length?items:[null]).map(x=>itemRow(sale,x)).join('')}</div><div class="spread"><small>Prices before tax · up to 60 items</small><b id="subtotal" aria-live="polite"></b></div>`
export function updateTotal(){
 const list=$('#items')
 if(!list)return
 let valid=true,sum=0n
 const cents=value=>{
  if(!/^\d{1,10}(\.\d{1,2})?$/.test(value))throw Error()
  const [n,r='']=value.split('.')
  return BigInt(n)*100n+BigInt(r.padEnd(2,'0'))
 }
 const cur=$('#dialog [name=currency]').value
 for(const item of all('.itemrow',list)){
  try{
   const n=cents($('[name=qty]',item).value),price=cents($('[name=price]',item).value),pct=cents($('[name=discount]',item).value||'0')
   const total=(n*price*(10000n-pct)+500000n)/1000000n
   if(total<=0)throw Error()
   sum+=total;$('output',item).textContent=cash(total,cur)
  }catch{valid=false;$('output',item).textContent='—'}
 }
 $('#subtotal').textContent=valid?'Subtotal '+cash(sum,cur)+' '+cur:'Complete each line'
}
export function itemsValue(el,p){
 if(!$('#items',el))return
 p.items=all('.itemrow',el).map(row=>Object.fromEntries(all('input,select',row).map(x=>[x.name,x.value.trim()])))
 for(const k of ['item','qty','price','discount','code'])delete p[k]
}
export function itemTable(d){
 return table(['Description','#Quantity','#Price','#Discount','#Amount'],d.items.map(x=>[h(x.item),minor(x.qty),cash(x.price,d.currency),minor(x.discount)+'%',cash(x.net,d.currency)]))
}
export function orderList(sale){
 const k=sale?'Sales':'Purchases'
 const list=evt('Order').filter(e=>(e.data.kind!=='Purchase order')===sale&&[e.ref,e.data.name,e.data.memo,e.data.kind,orderStatus(e).status,...e.data.items.map(x=>x.item)].join(' ').toLowerCase().includes(S.query.toLowerCase()))
 const create=sale?newBtn('newOrder','Quote','Quote')+newBtn('newOrder','Sales order','Sales order'):newBtn('newOrder','Purchase order','Purchase order')
 return panel(sale?'Quotes & sales orders':'Purchase orders',(list.length?table(['Reference','Type','Party','Issued','Valid / expected','#Before tax','Status'],list.reverse().map(e=>[btn('orderView',e.ref,'','link',e.id),h(e.data.kind),h(e.data.name),date(e.day,true),date(e.data.expires,true),cash(e.data.net,e.data.currency)+' '+e.data.currency,badge(orderStatus(e).status)])):'<p class="caption">Create an order here, then convert it to a reviewed '+(sale?'invoice':'bill')+'. No posting until conversion.</p>'),'<div class="row">'+create+'</div>')
}
function newOrder(kind){
 const sale=kind!=='Purchase order',list=eventList(sale?'Customer':'Supplier')
 if(!list.length)return modal('Add a contact first',note('Choose a trading party for this order.')+newBtn('contact','Add contact',sale?'Customer':'Supplier'))
 form('order','New '+kind.toLowerCase(),hidden('kind',kind)+select('contact',sale?'Customer':'Supplier',list)+input('ref',kind+' reference')+when()+input('expires',kind==='Quote'?'Valid until':'Expected delivery',dateIn(30),'date')+input('memo','Description')+select('currency','Currency',S.session.currencies,S.data.book.currency)+full(field('tag','Project / department'))+full(controls(sale))+full(note('Convert the whole order once. For split deliveries, enter separate orders. Confirm tax and rates at conversion. No journal is posted yet.')),'Save '+kind.toLowerCase(),true)
 updateTotal()
}
function orderView(id){
 const e=eventBy(id),d=e.data,st=orderStatus(e),bill=d.kind==='Purchase order'
 modal(d.kind+' · '+e.ref,`<div class="paper"><div class="spread"><h2>${h(S.data.book.name)}</h2>${badge(st.status)}</div>
 <h3>${h(d.name)}</h3><p>${h(d.address)}</p><p>${date(e.day,true)} · ${d.kind==='Quote'?'Valid through':'Expected'} ${date(d.expires,true)}</p><p>${h(d.memo)}</p>
 ${itemTable(d)}<h3>Total before tax · ${cash(d.net,d.currency)} ${d.currency}</h3>${st.reason?note(st.reason):''}</div>
 <footer>${btn('print','Print / PDF','Printer','outline')}${st.document?docLink(eventBy(st.document)):can()&&st.status!=='Cancelled'?btn('cancelOrder','Cancel order','','outline',id):''}${can()&&st.status==='Open'?btn('convert','Convert to '+(bill?'bill':'invoice'),'ArrowRight','primary',id):''}</footer>`,true)
}
export function itemSection(sale,source){
 if(source)return hidden('order',source.id)+full(note('Converting '+source.ref+' · Whole order only. Keep the agreed contact, currency and all quantities. Review the tax treatment and dates.'))+full(controls(sale,source.data.items))
 return full(`<div class="spread"><span class="caption">One total or an itemized document</span>${btn('itemize','Use line items','Plus','outline small',sale?'sale':'purchase')}</div>`)+
 `<div id="simple" class="fields full">${select('code',sale?'Revenue account':'Expense account',itemAccount(sale),sale?'4100':'5100')+amt('Amount before tax')}</div>`
}
function contactForm(kind,id){
 const x=id?eventBy(id):null,y=x&&current(x),d=y?.data||{}
 const f=(k,l)=>field(k,l,d[k]||'')
 form(id?'changeContact':'contact',x?'Update '+x.ref:'Add '+kind.toLowerCase(),(x?hidden('id',id)+hidden('contactVersion',y.id)+full(input('change','Reason for update')):hidden('kind',kind)+full(input('name','Display name')))+
 f('person','Contact person')+f('reference','Customer or vendor number')+f('email','Email')+f('website','Website')+f('phone','Phone')+f('mobile','Mobile')+full(f('address','Postal address'))+f('terms','Payment terms')+f('taxNote','Tax evidence reference')+full(f('notes','Notes')),'Save contact',true)
}
function contactView(id){
 const x=eventBy(id),changes=evt('Contact update').filter(y=>y.parent==id).reverse(),info=current(x).data
 const docs=S.data.events.filter(e=>e.parent==id&&['Invoice','Bill','Expense'].includes(e.kind))
 const balances=new Map()
 for(const e of docs){
  if(e.kind==='Expense')continue
  const paid=totals(S.data.events.filter(y=>y.parent===e.id&&['Payment','Credit','Move in','Move out','Credit applied'].includes(y.kind)),y=>y.data.original)
  balances.set(e.data.currency,(balances.get(e.data.currency)||0n)+BigInt(e.data.gross)-paid)
 }
 modal(x.ref,`<div class="spread">${badge(x.kind)}<b>${[...balances].map(([k,n])=>'Open '+cash(n,k)+' '+k).join(' · ')}</b></div>${sourceContact(info)}
 ${table(['Date','Type','Document','#Total'],docs.reverse().map(e=>[date(e.day,true),e.kind,docLink(e),cash(e.data.gross,e.data.currency)+' '+e.data.currency]),'No linked documents.')}
 ${changes.length?'<details><summary>Contact changes</summary>'+changes.map(y=>btn('record',date(y.day,true)+' · '+y.data.change,'','link',y.id)).join(' ')+'</details>':''}
 <footer>${can()?btn('editContact','Edit contact','','outline',id):''}${btn('statement','Statement','FileText','outline',id)}${can()?btn('forContact',x.kind==='Customer'?'New invoice':'New bill','Plus','primary',id):''}</footer>`,true)
}
function sourceContact(d){
 const labels={person:'Attention',email:'Email',phone:'Phone',mobile:'Mobile',address:'Address',terms:'Terms',reference:'Reference',website:'Website',taxNote:'Tax notes',notes:'Notes'}
 return '<dl class="pairgrid">'+Object.entries(labels).filter(([k])=>d[k]).map(([k,v])=>'<div><dt>'+v+'</dt><dd>'+h(d[k])+'</dd></div>').join('')+'</dl>'
}
export function commerceAction(a,v,el,issue){
 switch(a){
 case 'newOrder':newOrder(v);break
 case 'orderView':orderView(v);break
 case 'cancelOrder':form(a,'Cancel '+eventBy(v).ref,hidden('id',v)+when()+input('reason','Reason for cancellation')+full(note('Keep the original and its cancellation in history. No ledger amount changes.')),'Confirm cancellation');break
 case 'convert':{const x=eventBy(v);issue(x.data.kind==='Purchase order'?'Bill':'Invoice',x);break}
 case 'itemize':{
  const simple=$('#simple'),item=$('[name=memo]').value,code=$('[name=code]',simple).value,price=$('[name=amount]',simple).value
  simple.outerHTML=full(controls(v==='sale'));el.parentElement.remove()
  $('#items [name=item]').value=item;$('#items [name=code]').value=code;$('#items [name=price]').value=price
  updateTotal();break}
 case 'addItem':if(all('.itemrow').length>=60)throw Error('Use up to 60 lines.');$('#items').insertAdjacentHTML('beforeend',itemRow($('#items').dataset.sale==='true'));updateTotal();$('#items .itemrow:last-child input').focus();break
 case 'deleteItem':if(all('.itemrow').length===1)throw Error('Keep at least one item.');el.closest('.itemrow').remove();updateTotal();break
 case 'contactView':contactView(v);break
 case 'contact':contactForm(v);break
 case 'editContact':contactForm(eventBy(v).kind,v);break
 case 'forContact':issue(eventBy(v).kind==='Customer'?'Invoice':'Bill');$('#dialog [name=contact]').value=v;break
 case 'transfer':form(a,'Bank transfer or card payment',when()+input('ref','Reference')+select('fromBank','From bank or cash',bankList())+select('toBank','To bank, cash or credit card',bankList(true).filter(([k])=>k!==bankList()[0][0]).concat(bankList().slice(0,1)))+amt('Amount transferred')+input('memo','Description')+amt('Bank fee','fee','0',true)+select('feeCode','Fee expense account',itemAccount(false))+full(note('Record a transfer that already occurred. Check both bank lines, including any fee, before posting.')),'Review transfer',true);break
 default:return false
 }
 return true
}


export function statementView(id){
 const x=eventBy(id),d=current(x).data
 const documents=S.data.events.filter(e=>e.parent==id&&['Invoice','Bill'].includes(e.kind)&&e.day<=S.end)
 const links=new Map(documents.map(e=>[e.id,e]))
 const transactions=S.data.events.filter(e=>e.day<=S.end&&(links.has(e.id)||links.has(e.parent)&&['Payment','Credit','Move in','Move out','Credit applied'].includes(e.kind)))
 const currencies=[...new Set(documents.map(e=>e.data.currency))].sort()
 const sections=currencies.map(code=>{
  let balance=0n,opening=0n
  const rows=[]
  for(const event of transactions){
   const doc=links.get(event.id)||links.get(event.parent)
   if(doc.data.currency!==code)continue
   const change=doc===event?BigInt(event.data.gross):-BigInt(event.data.original)
   balance+=change
   if(event.day<S.start){opening=balance;continue}
   rows.push([date(event.day,true),h(event.kind),h(event.ref),doc===event?date(doc.data.due,true):docLink(doc),cash(change,code),cash(balance,code)])
  }
  rows.unshift([date(S.start,true),'Opening','','','',cash(opening,code)])
  return `<div class="spread"><h3>${code}</h3><b>Closing balance ${cash(balance,code)}</b></div>`+table(['Date','Type','Reference','Due / applies to','#Change','#Balance'],rows)
 }).join('')
 modal(x.kind+' statement · '+x.ref,`<div class="paper"><h2>${h(S.data.book.name)}</h2><p>${h(x.ref)}<br>${h(d.address)}</p><p>${date(S.start,true)} – ${date(S.end,true)}</p>${sections||empty('No invoices or bills for this contact through the selected end date.')}</div><footer>${btn('statementPeriod','Change period','CalendarDays','outline',id)+btn('contactView','Contact','','outline',id)+btn('print','Print / PDF','Printer','primary')}</footer>`,true)
}
