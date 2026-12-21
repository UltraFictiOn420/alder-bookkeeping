import {$,S,h,cash,table,input,select,btn,api,brand,toast} from './ui.js'

export function openWindow(book,options,first,openAll){
 const money=value=>cash(value,book.currency)
 let info=first
 function draw(result){
  if(options.page===1)info=result
  const audit=options.mode==='audit'
  const pager=(key,label,disabled=false)=>'<button type="button" class="btn outline" data-window="'+key+'" '+(disabled?'disabled':'')+'>'+label+'</button>'
  const cells=audit?result.rows.map(r=>[r.id,h(r.stamp),h(r.name),h(r.action),h(r.detail)]):
    result.rows.map(r=>[h(r.day),'J'+r.journal,h(r.code),h(r.memo),h(r.tag),r.amount>0?money(r.amount):'',r.amount<0?money(-r.amount):''])
  const heading=audit?['ID','Recorded','User','Action','Detail']:['Date','Journal','Account','Description','Dimension','#Debit','#Credit']
  const tile=(label,value)=>'<section><small>'+label+'</small><strong>'+money(value)+'</strong></section>'
  document.title='Quick view · '+book.name+' · Alder Books'
  $('#app').innerHTML=`<main id="main" class="quickBooks"><div class="spread">${brand()}<div class="row">${btn('switch','Businesses','Building2','outline')}${btn('logout','Sign out','','outline')}</div></div>
  <div class="spread"><div><div class="eyebrow">QUICK VIEW · ${h(book.currency)}</div><h1>${h(book.name)}</h1></div>
  <button type="button" class="btn primary" data-window="full">Open full workspace</button></div>
  <p>Review balances and search 100 rows at a time. Open the full workspace to post entries, print reports or export all rows.</p>
  <form id="viewRange" class="row">${input('start','From',options.start,'date')+input('end','Through',options.end,'date')+
   select('mode','Records',[['ledger','Ledger'],['audit','Audit trail']],options.mode)+select('direction','Order',[['desc','Newest first'],['asc','Oldest first']],options.direction)+input('term','Search',options.term,'search','maxlength="120" data-opt')}
  <button class="btn primary" type="submit">Refresh</button></form>
  <div class="windowTotals">${tile('Bank at cutoff',info.bank)+tile('Profit for period',info.income)+tile('Trial debits',info.debit)+tile('Trial credits',info.credit)}</div>
  <section class="panel"><div class="spread"><div><h2>${audit?'Audit trail · all dates':'General ledger · '+h(options.start)+' to '+h(options.end)}</h2>
  <p>Totals apply to the company, before search. ${audit?'Audit dates reflect the time of entry.':''}</p></div>
  <div class="row">${pager('prev','Previous',options.page===1)}<strong aria-live="polite">Page ${options.page}</strong>${pager('next','Next',!result.more)}</div></div>
  ${table(heading,cells)}</section></main>`
  const root=$('.quickBooks')
  async function update(page){
   if(S.busy)return
   S.busy=true
   try{
    const next={...options,...(page===0?Object.fromEntries(new FormData($('#viewRange'))):{}),page:page||1,revision:info.revision}
    const r=await api('ledgerWindow',next)
    options=next
    draw(r)
   }catch(e){toast(e.message)}finally{S.busy=false}
  }
  $('#viewRange').onsubmit=e=>{e.preventDefault();e.stopPropagation();update(0)}
  root.onclick=async e=>{
   const key=e.target.closest('[data-window]')?.dataset.window
   if(!key||S.busy)return
   if(key==='full'){
    S.busy=true
    try{await openAll(options.start,options.end)}catch(e){toast(e.message)}finally{S.busy=false}
   }else await update(options.page+(key==='next'?1:-1))
  }
 }
 draw(first)
 window.scrollTo(0,0)
}
