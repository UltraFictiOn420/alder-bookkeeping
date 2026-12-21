import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {itemRow,updateTotal,commerceAction} from './commerce.js'
import {dates} from './terms.js'
import {openForm,journalLine,updateDifference} from './forms.js'
const active=()=>$('dialog[open] form[data-action=issue],dialog[open] form[data-action=journal]')
const itemOf=id=>S.data.unfinished.find(x=>x.workId===id)
const keyOf=el=>el.dataset.workId?{workId:el.dataset.workId,workRevision:el.dataset.workRevision}:{}
const changed=()=>active()?.dataset.changed==='yes'

export function workList(sale){
 const list=S.data.unfinished.filter(x=>sale==='journal'?x.kind==='Journal':x.kind!=='Journal'&&(x.kind==='Invoice')===sale)
 if(!list.length)return ''
 return panel(sale==='journal'?'Your unfinished journals':'Your unfinished documents',table(['Reference','Type','Description','Saved',''],list.map(x=>[
  h(x.fields.ref||'Untitled'),h(x.kind),h(x.fields.memo||x.items[0]?.item||'—'),h(new Date(x.saved).toLocaleString(S.locale)),
  btn('resumeWork','Resume','FileText','outline small',x.workId)+btn('removeWork','Discard','','plain small',x.workId)])),badge('Unposted','gold'))
}
function collect(el){
 const fields=Object.fromEntries(new FormData(el)),kind=fields.kind
 if(el.dataset.action==='journal'){
  const items=all('.jline',el).map(r=>Object.fromEntries(['code','debit','credit'].map(k=>[k,$('[data-'+k+']',r).value])))
  fields.cursor=el.dataset.cursor||'0';fields.position=el.dataset.position||'0'
  return {kind:'Journal',items,fields,...keyOf(el)}
 }
 delete fields.kind
 for(const k of ['distinct','distinctFrom','distinctReason','reviewedPurchases'])delete fields[k]
 const items=all('.itemrow',el).map(row=>Object.fromEntries(all('input,select',row).map(x=>[x.name,x.value])))
 for(const k of Object.keys(items[0]||{}))delete fields[k]
 return {kind,items,fields,...keyOf(el)}
}
function restore(root,values){
 for(const [k,v] of Object.entries(values)){
  const el=$('[name="'+k+'"]',root)
  if(!el)continue
  if(el.type==='checkbox')el.checked=!!v
  else el.value=v
 }
}
export function workKey(el){return keyOf(el)}
export async function resumeWork(id,issue){
 const x=itemOf(id)
 if(x.kind==='Journal')await openForm('journal')
 else issue(x.kind)
 const el=active()
 if(!el)return
 el.dataset.workId=x.workId
 el.dataset.workRevision=x.workRevision
 $('#dialogtitle').textContent='Resume '+x.kind.toLowerCase()
 restore(el,x.fields)
 if(x.kind==='Journal'){
  $('#lines',el).innerHTML=x.items.map(()=>journalLine()).join('')
  all('.jline',el).forEach((r,i)=>{for(const k of ['code','debit','credit'])$('[data-'+k+']',r).value=x.items[i][k]||''})
  updateDifference()
  const t=all('input,select',el)[+x.fields.cursor]
  if(t){t.focus();if(t.type==='text')t.setSelectionRange(+x.fields.position,+x.fields.position)}
  return
 }
 if(el.elements.dueMode&&!x.fields.dueMode)el.elements.dueMode.value='manual'
 dates(el)
 $('.fx',el).hidden=x.fields.currency===S.data.book.currency
 if(x.items.length){
  commerceAction('itemize',x.kind==='Invoice'?'sale':'purchase',$('[data-act=itemize]',el))
  $('#items',el).innerHTML=x.items.map(()=>itemRow(x.kind==='Invoice')).join('')
 }
 all('.itemrow',el).forEach((row,i)=>restore(row,x.items[i]))
 updateTotal()
 $('[name=ref]',el).focus()
}
export function askRemoval(id){
 const x=itemOf(id)
 modal('Discard unfinished '+x.kind.toLowerCase()+'?',note('Remove '+(x.fields.ref||'this draft')+' from your unfinished documents? This cannot be undone.')+
 '<footer>'+btn('close','Keep draft','','outline')+btn('eraseWork','Discard draft','Trash2','primary',id)+'</footer>')
}
export async function storeWork(id,reload){
 const el=active(),x=id?itemOf(id):null
 const payload=x?{workId:x.workId,workRevision:x.workRevision}:collect(el)
 const saved=await api(x?'discardWork':'saveWork',{...payload,request:crypto.randomUUID()})
 if(el)el.dataset.changed=''
 if(!x)S.page=payload.kind==='Journal'?'Accounting':payload.kind==='Invoice'?'Sales':'Purchases'
 await reload()
 toast(x?'Draft discarded':'Saved in your unfinished documents')
 return saved
}
export function protect(){
 if(!changed())return false
 const el=active(),dlg=$('#dialog'),converted=!!$('[name=order]',el)
 if(!$('#workPrompt'))$('.dialoghead',dlg).insertAdjacentHTML('afterend',
  `<div id="workPrompt" role="alert"><b>Keep your changes?</b><p>${converted?'The source order will remain available.':el.dataset.workId?'Closing without saving keeps the last saved draft.':'Save to finish this document later.'}</p>
  <div class="row">${btn('keepWork','Keep editing','','outline')}${btn('dropChanges','Discard changes','','plain')}${converted?'':btn('storeWork',el.dataset.action==='journal'?'Save incomplete':'Save unfinished','','primary')}</div></div>`)
 dlg.scrollTop=0
 $('[data-act=keepWork]').focus()
 return true
}
for(const name of ['input','change','click'])document.addEventListener(name,e=>{
 const el=active()
 if(!el||!el.contains(e.target))return
 if(el.dataset.action==='journal'&&name!=='click'){el.dataset.cursor=all('input,select',el).indexOf(e.target);el.dataset.position=e.target.selectionStart||0}
 if(name==='click'&&!e.target.closest('[data-act=addItem],[data-act=deleteItem],[data-act=itemize],[data-act=addLine],[data-act=removeLine]'))return
 el.dataset.changed='yes'
},true)
window.addEventListener('beforeunload',e=>{if(changed()){e.preventDefault();e.returnValue=true}})
export function reviewCell(r){
 if(r.duplicate)return badge('Skip duplicate','gold')
 if(!r.conflict)return r.possible?badge('Review · '+r.possible+' similar','gold'):badge('New','green')
 return `<div class="refConflict">${badge(r.similar?'Also seen as '+r.similar:'Reused reference','gold')}
 <b>Compare with ${r.priorCount>4?'the last 4 of '+r.priorCount:'earlier rows'}</b>
 ${r.prior.map(x=>`<small>${h(x.ref)} · ${x.sourceLine?"file row "+x.sourceLine:"saved"} · ${h(x.day)} · ${cash(x.amount)}<br>${h(x.memo)}</small>`).join('')}
 <select aria-label="Decision for ${h(r.ref)}" data-conflict="${h(r.review)}"><option value="">Choose after review</option><option value="skip">Skip incoming row</option><option value="keep">Keep as separate row</option></select><input aria-label="Reason for row ${r.sourceLine}" placeholder="Optional review note" maxlength="180" data-reason></div>`
}
export function decisions(p){
 if(p.action==='import'){
  p.decisions={};p.reasons={}
  for(const el of all('[data-conflict]')){
   if(!el.value){el.focus();throw Error('Choose how to handle each reused reference before importing.')}
   p.decisions[el.dataset.conflict]=el.value
   p.reasons[el.dataset.conflict]=el.nextElementSibling.value
  }
 }
 return p
}
