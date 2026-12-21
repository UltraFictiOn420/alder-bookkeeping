import {S,h,btn,evt,eventBy,select,input,when,amt,full,note,bankList,cash,minor,table,modal,form,hidden,senior} from './ui.js'

const actions=['Payment','Credit','Move in','Move out','Credit applied']
const remaining=e=>S.data.events.filter(x=>x.parent===e.id&&actions.includes(x.kind)).reduce((n,x)=>n-x.data.original,e.data.gross)
const targets=(doc,value)=>evt(doc.kind).filter(x=>x.parent===doc.parent&&x.id!==doc.id&&remaining(x)>=value&&x.data.currency===S.data.book.currency).map(x=>[x.id,x.ref+' · '+cash(remaining(x))+' open'])
const explanation=()=>full(input('reason','Reason for the correction'))
function current(x){
 return evt('Move in').filter(e=>e.data.payment===x.id).sort((a,b)=>a.id-b.id).at(-1)?.parent||x.parent
}
export function correctionForm(a,v){
 if(a==='swapMatches'){
  const choices=S.data.matches.map(m=>{
    const bank=eventBy(m.bankrow),line=S.data.lines.find(x=>x.id===m.line)
    return line?.code===v&&bank&&bank.data.amount===line.amount?[m.bankrow+'/'+line.id,eventBy(m.closing).day+' · '+bank.ref+' '+bank.data.memo+' → J'+line.journal+' '+line.memo+' · '+cash(line.amount)]:null
  }).filter(Boolean)
  if(choices.length<2)throw Error('At least two individual matches are needed.')
  const history=evt('Match correction').filter(e=>eventBy(e.parent).data.bank===v)
  return form(a,'Correct a crossed match',full(note('Choose two equal, individual matches on the same open statement. Their links will swap. Original records and later balances stay intact. Cheques and grouped deposits are excluded.'))+
    full(select('first','First bank row → current journal',choices))+full(select('second','Second bank row → current journal',[['','Choose the other row'],...choices]))+
    when()+explanation()+full('<label class="check"><input type="checkbox" required>I compared both descriptions and verified the corrected links.</label>')+
    (history.length?full(table(['Date','First row','Second row','Reason'],history.map(e=>[e.day,...e.data.before.map(r=>h(r.description)),h(e.data.reason)]))):''),'Swap links',true)
 }
 const e=eventBy(v),d=e.data
 if(a==='credit'){
  const amount=remaining(e),sale=e.kind==='Invoice'
  const options=evt('Stock').filter(x=>x.data.units<0&&!evt('Return decision').some(r=>r.parent===x.id)).map(x=>[x.id,x.day+' · '+x.ref+' · '+x.data.sku+' · '+(-x.data.units)+' units · '+cash(-x.data.value)])
  const stock=sale&&options.length?full(select('returnTo','What happened to the goods?',[['price','Price credit only'],['restock','Full return to saleable inventory'],['damaged','Damaged goods · leave cost expensed']]))+
   full(select('stock','Stock issue · for a physical return only',[['none','No stock movement'],...options])):''
  return form(a,'Credit note · '+e.ref,hidden('id',v)+when()+input('ref','Credit note reference')+
   amt('Total credit including tax · '+d.currency,'amount',amount?minor(amount):'')+input('memo','Reason')+stock+
   full(note(amount?'Partial credits require a single domestic line and one ordinary tax at most. A physical return restores a whole issue at its recorded cost.':'A paid supplier credit becomes an asset. Reopen this bill and choose Correct allocation to apply or refund it.')),'Review credit',true)
 }
 if(a==='adjustTrade'){
  const payments=evt('Payment').filter(x=>current(x)===e.id)
  const credits=evt('Supplier credit').filter(x=>x.parent===e.id)
  const history=evt('Move in').filter(x=>x.parent===e.id||evt('Move out').some(y=>y.parent===e.id&&y.data.payment===x.data.payment))
  const line=x=>evt('Credit resolution').find(y=>y.parent===x.id)
  return modal('Corrections · '+e.ref,note('Move a whole payment to another open document for this party. The original bank movement remains intact.')+
   table(['Payment','Date','#Amount',''],payments.map(x=>[h(x.ref),x.day,cash(x.data.original,d.currency),btn('movePayment','Move payment','','outline small',x.id)]),'No cash payment is allocated here.')+
   (credits.length?table(['Supplier credit','#Amount','Action'],credits.map(x=>[h(x.ref),cash(x.data.original),line(x)?h(line(x).data.kind):btn('useCredit','Apply or refund','','outline small',x.id)])):'')+
   (history.length?table(['Date','From','To','Reason'],history.map(x=>[x.day,h(x.data.source),h(x.data.target),h(x.data.reason)])):''))
 }
 if(a==='movePayment'){
  const source=eventBy(current(e)),options=targets(source,d.original)
  if(!options.length)throw Error('This party needs another open domestic document with enough remaining balance.')
  return form(a,'Move payment · '+e.ref,hidden('id',v)+hidden('source',source.id)+full(note('Reassign '+cash(d.original)+' from '+source.ref+' without posting cash again.'))+
    when()+select('target','Apply to',options)+explanation(),'Move payment')
 }
 if(a==='useCredit'){
  const options=targets(eventBy(e.parent),d.original)
  return form(a,'Use '+cash(d.original)+' supplier credit',hidden('id',v)+when()+input('ref','Reference')+
   full(select('target','Choose one use',[['refund','Refund to bank'],...options]))+select('bank','Bank for a refund',bankList())+explanation(),'Review entry')
 }
}

