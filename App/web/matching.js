import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

function named(x){
 if(x.data.amount>=0)return 0
 const ref=(x.data.reference||x.ref).replace(/^[^/]*\//,'').trim(),nums=new Set()
 for(const v of [x.data.memo.trim(),ref]){
  for(const m of v.matchAll(/\b(?:cheque|check|chq|ck)[\s-]*(?:no\.?)?[\s#:-]*(\d{1,9})\b/ig))if(+m[1])nums.add(+m[1])
  if(/^\d{1,9}$/.test(v)&&S.data.instruments.some(k=>k.bank===x.data.bank&&k.serial===+v))nums.add(+v)
 }
 const ids=[...nums]
 return ids.length>1?ids.join(' / '):ids[0]||0
}
const serial=l=>S.data.instruments.find(k=>k.line===l.id&&k.active)?.serial
const lineName=l=>(serial(l)?'Cheque '+serial(l)+' · ':'')+'J'+l.journal+' · '+date(l.day,true)+' · '+l.memo
export function bankChoices(available){
 const byAmount=new Map()
 for(const l of available){
  if(!byAmount.has(l.amount))byAmount.set(l.amount,[])
  byAmount.get(l.amount).push(l)
 }
 return x=>{
  const choices=byAmount.get(x.data.amount)||[],n=named(x),many=choices.length>16
  const exact=choices.filter(l=>n?serial(l)===n:l.day===x.day&&!serial(l))
  const selected=exact.length===1?exact[0]:null
  const blocked=n&&!choices.some(l=>serial(l)===n)
  const visible=many?(selected?[selected]:[]):choices.filter(l=>!n||serial(l)===n)
  return `<div class="bankPick"><select aria-label="Match ${h(x.data.reference||x.ref)}" data-day="${x.day}" data-match="${x.id}" ${many&&!selected?'hidden':''}>${opts([['','Choose a line'],...visible.map(l=>[l.id,lineName(l)])],selected?.id||'')}</select>
   ${btn('pickLines',many?'Search '+choices.length+' lines':x.data.amount>0?'Split / fee':'Review','','outline small',x.id)}
   <small data-summary>${blocked?'Cheque '+n+' conflicts with the register. '+(senior()?'Review the bank evidence.':'Refer this to an owner or reviewer.'):''}</small></div>`
 }
}

export function pickLines(id){
 const row=eventBy(id),d=row.data,n=named(row)
 const select=$('[data-match="'+id+'"]')
 const taken=new Set(S.data.matches.map(x=>x.line))
 const days=select.closest('form').elements.day.value
 const available=S.data.lines.filter(x=>x.code===d.bank&&!taken.has(x.id)&&x.day<=days&&
   (d.amount>0?x.amount>0:x.amount===d.amount))
 const chosen=new Set(select.value?select.value.split(',').map(Number):[])
 const group=d.amount>0
 modal(group?'Build deposit':'Identify payment',
  '<p>'+h(d.memo)+' · '+date(row.day,true)+' · <b>'+cash(d.amount)+'</b></p>'+
  input('look','Find a line by journal, date, amount or memo','','search','data-opt autocomplete="off"')+
  '<div id="pickRows"></div><div class="spread"><span id="found"></span><div>'+btn('prevLines','Previous','','outline small')+btn('nextLines','Next','','outline small')+'</div></div>'+
  (group?input('fee','Processing fee to post to 5800',select.dataset.fee||'','text','data-opt inputmode="decimal"'):'')+
  '<div id="sumLines" aria-live="polite"></div><div id="mismatch" hidden>'+note('This statement names cheque '+n+'. A different selection requires the owner or reviewer to verify the bank evidence.')+
   input('proof','Bank evidence and reason',select.dataset.reason||'')+'<label class="check"><input type="checkbox" id="verifiedNumber">I verified this number against the bank record.</label></div>'+
  '<footer>'+btn('close','Cancel','','plain')+btn('clearLines','Clear selection','','outline')+btn('useLines','Use selection','','primary')+'</footer>',true)
 let page=0
 const search=$('[name=look]'),fee=$('dialog [name=fee]'),pick=$('#pickRows'),status=$('#sumLines')
 function show(){
  const q=search.value.trim().toLowerCase()
  const list=available.filter(l=>!q||(lineName(l)+' '+minor(l.amount)+' '+l.day).toLowerCase().includes(q))
  const start=page*50
  pick.innerHTML=list.slice(start,start+50).map(l=>`<label class="bankChoice"><input type="${group?'checkbox':'radio'}" name="candidate" value="${l.id}" ${chosen.has(l.id)?'checked':''}><span>${h(lineName(l))}</span><b>${cash(l.amount)}</b></label>`).join('')||note('No entries match. Check the statement end date and payment account.')
  pick.scrollTop=0
  $('#found').textContent=list.length?String(start+1)+'–'+Math.min(start+50,list.length)+' of '+list.length:'No matches'
  $('[data-act=prevLines]').disabled=!page
  $('[data-act=nextLines]').disabled=start+50>=list.length
  update()
 }
 function update(){
  const lines=available.filter(l=>chosen.has(l.id)),f=fee?.value.trim()||'0'
  const valid=/^\d{1,10}(\.\d{1,2})?$/.test(f)
  const amount=valid?Number(f.split('.')[0])*100+Number((f.split('.')[1]||'').padEnd(2,'0')):0
  const gap=d.amount+amount-lines.reduce((a,l)=>a+l.amount,0)
  const bad=n&&lines.some(l=>serial(l)!==n)
  $('#mismatch').hidden=!bad||!senior()
  status.className='delta'+(gap===0&&valid?' ok':'')
  status.textContent=lines.length+' selected · '+(valid?'Difference '+cash(gap):'Check fee')+(bad&&!senior()?' · Refer to an owner or reviewer':'')
  $('[data-act=useLines]').disabled=!!(gap||!valid||!lines.length||lines.length!==chosen.size||bad&&!senior())
  return lines
 }
 pick.onchange=e=>{$('#verifiedNumber').checked=false;$('dialog [name=proof]').value='';if(!group)chosen.clear();const id=+e.target.value;if(e.target.checked)chosen.add(id);else chosen.delete(id);update()}
 search.oninput=()=>{page=0;show()}
 if(fee)fee.oninput=update
 const on=(k,fn)=>{$('[data-act='+k+']').onclick=e=>{e.stopPropagation();fn()}}
 on('nextLines',()=>{page++;show()});on('prevLines',()=>{page--;show()})
 on('clearLines',()=>{chosen.clear();show();select.value='';select.dataset.reason='';select.dataset.fee='';select.closest('.bankPick').querySelector('[data-summary]').textContent='';$('#dialog').close()})
 on('useLines',()=>{
  const lines=update(),bad=n&&lines.some(l=>serial(l)!==n)
  if(bad&&!senior())return
  const proof=$('dialog [name=proof]').value.trim()
  if(bad&&(!proof||!$('#verifiedNumber').checked)){error(Error('Enter evidence and confirm the number.'));return}
  const label=lines.length===1?lineName(lines[0]):lines.length+' bank movements'
  const opt=new Option(label,lines.map(l=>l.id).join(','),true,true)
  select.replaceChildren(new Option('Choose a line',''),opt)
  select.hidden=false
  select.dataset.reason=bad?proof:''
  select.dataset.serial=bad?serial(lines[0])||'':''
  select.dataset.fee=fee?.value.trim()||''
  select.closest('.bankPick').querySelector('[data-summary]').textContent=bad?'Number reviewed':select.dataset.fee?'Fee '+select.dataset.fee:''
  $('#dialog').close();select.focus()
 })
 show();search.focus()
}
export function matchData(el,p){
 return all('[data-match]',el).filter(x=>x.value&&x.dataset.day<=p.day).flatMap(x=>x.value.split(',').map((line,i)=>({
  row:x.dataset.match,line,fee:i===0?x.dataset.fee||'':'',serial:x.dataset.serial||'',verified:x.dataset.reason?'yes':'',reason:x.dataset.reason||''})))
}

