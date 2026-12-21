import {$,all,S,h,icon,btn,api,iso,table,select,input,note,modal,full,download,toast,minor,evt} from './ui.js'
let data,preview,reference,record
const button=(a,title,style='outline',v='')=>btn('move'+a,title,'',style,v)
const dollars=v=>Number(minor(v)).toLocaleString('en-CA',{style:'currency',currency:'CAD'})
const fold=(title,body,open=false)=>`<details class="folder moveGroup" ${open?'open':''}><summary>${h(title)}</summary>${body}</details>`
function progress(n){
 return `<ol class="moveSteps">${['Choose records','Match accounts','Verify & transfer'].map((title,i)=>`<li class="${i<n?'done':i===n?'active':''}" ${i===n?'aria-current="step"':''}><span>${i<n?'✓':i+1}</span>${title}</li>`).join('')}</ol>`
}
function source(){
 const d=data
 modal('Import from Simply Accounting / Sage 50',progress(0)+
 `<div class="moveBox"><div><b>Try the entire transfer</b><p>Use a fictional Edmonton bike shop with 13 files, including pay history and unpaid invoices.</p></div>${button('Example','Try sample transfer','primary')}</div>
 <form id="moveStart"><div class="fields">
 ${full(`<div class="moveDrop"><label for="moveFiles">${icon('Upload',22)} Choose Canadian exports</label>
 <input type="file" id="moveFiles" multiple accept=".csv,.txt">
 <span class="caption">Drop CSV or text files here · up to 5 MB in total</span>
 <div id="moveList"></div></div><details class="moveGroup"><summary>Connect directly to Sage 50 · experimental</summary><p>Uses a local 64-bit ODBC data source. Only supported lists are read. Add export files for balances and history.</p><label class="check"><input id="moveAuth" type="checkbox"> I have read-only access to fictional company data.</label><div class="spread">${button('Native','Read a Windows Sage connection','link')}</div><p id="moveReaderStatus" role="status"></p></details>${button('Clear','Clear files','link')}`)}
 ${input('name','New company name',d.name,'text','maxlength="90"')+input('cutoff','Balances through',d.cutoff,'date')}
 ${select('region','Province or territory',S.session.regions.CA,d.region)+select('dateOrder','Source dates',[['ymd','Year first · 2026-12-31'],['mdy','Month first · 12/31/2026'],['dmy','Day first · 31/12/2026']],d.dateOrder)}
 ${full(fold('Company details · CAD',`<div class="fields">${input('city','City',d.city,'text','data-opt')+input('structure','Business structure',d.structure)+select('framework','Framework',S.session.frameworks.CA,d.framework)+select('fiscal','First fiscal month',Array.from({length:12},(_,i)=>[i+1,new Date(2025,i,1).toLocaleString('en-CA',{month:'long'})]),d.fiscal)}</div>`))}
 </div>${note('Fictional data only. Books, backups and downloads are unencrypted. No records are sent to an online service.')}
 <footer>${button('Guide','Export instructions & templates','link')}<button type="submit" class="btn primary">Analyse files</button></footer></form>`,true)
 fileList()
 const zone=$('.moveDrop')
 zone.ondragover=e=>{e.preventDefault();zone.classList.add('over')}
 zone.ondragleave=()=>zone.classList.remove('over')
 zone.ondrop=e=>{e.preventDefault();zone.classList.remove('over');addFiles(e.dataTransfer.files).catch(showError)}
}
function showError(e){const box=$('#dialog .error');box.textContent=e.message;box.hidden=false;box.scrollIntoView({block:'nearest'})}
function fileList(){
 const box=$('#moveList')
 if(box)box.innerHTML=data.files.map((f,i)=>`<div class="moveToken">${h(f.name)}${btn('moveRemove','Remove','','link small',i)}</div>`).join('')
}
function capture(){
 const form=$('#moveStart')
 if(form)Object.assign(data,Object.fromEntries(new FormData(form)))
}
async function addFiles(collection){
 const chosen=Array.from(collection)
 if(chosen.reduce((s,x)=>s+x.size,0)>5000000||data.files.length+chosen.length>25)throw Error('Choose up to 25 files totalling at most 5 MB.')
 const list=[]
 for(const f of chosen){
  if(!/\.(csv|txt)$/i.test(f.name))throw Error('Export CSV or text files. Do not choose a .SAI, .CAB, workbook or PDF.')
  const bytes=await f.arrayBuffer()
  let text
  try{text=new TextDecoder('utf-8',{fatal:true}).decode(bytes)}catch{text=new TextDecoder('windows-1252').decode(bytes)}
  if([...data.files,...list].some(x=>x.name===f.name&&x.text===text))throw Error(f.name+' is already selected.')
  list.push({name:f.name,text})
 }
 data.files.push(...list)
 data.mapping={}
 fileList()
}
function guide(){
 modal('Get records from Sage 50 Canada',`<div class="moveGuide">
 <h3>1 · Export records</h3><p>On a fictional copy, use File → Import/Export → Export Records. Choose the Sage 50 record format. Export accounts, vendors, customers, employees, inventory or projects. Keep the first row with the version, country and record type.</p>
 <h3>2 · Add balances and history</h3><p>The record exports alone have no balances or wage rates. Use the example schedules below to prepare CSVs with the same headings. Choose a common cutoff. Use positive amounts and CAD. Include only unpaid amounts on open items. For stock, supply whole units and total cost. Pay setup is for active staff only. Leave is in hours.</p>
 <p>For posted history, include an opening journal and all movements up to the cutoff. Every journal and the complete trial balance must agree. Historical detail stays searchable. The opening entries alone affect the new books. Prior pay is for reference only.</p>
 <h3>3 · Check your new company</h3><p>Review every mapping and exception. Alder makes a local backup before saving. You can undo an unchanged transfer from Overview. This archives only that new company.</p>
 <div class="moveTemplates">${reference.files.map((x,i)=>button('Template',x.name,'outline small',i)).join('')}</div>
 <p>Optional Windows reader · Use a local, configured Sage ODBC connection and a read-only account. This experimental route reads compatible record lists only. Add balance schedules separately. Keep your original Sage folder and backups.</p>
 </div><footer>${button('Source','Back to files','primary')}</footer>`,true)
}
async function map(){
 const r=await api('transferMap',data)
 const mappings=table(['Source account','Class','Alder code','Destination'],r.mapping.map(a=>[h(a.source+' · '+a.name),h(a.kind),`<input type="text" maxlength="12" inputmode="numeric" required pattern="[0-9]{3,12}" aria-label="Destination for ${h(a.source)}" data-source="${h(a.source)}" value="${h(a.code)}">`,h(a.code+' · '+a.label)]))
 modal('Match the accounts',progress(1)+`<p><b>${h(data.name)}</b> · ${h(data.region)} · CAD · through ${h(data.cutoff)}</p>`+
 fold(r.sources.length+' files analysed',table(['File','Records','Format','#Rows'],r.sources.map(x=>[h(x.name),h(x.kind),h(x.version),x.rows])),!r.mapping.length)+
 `<form id="moveMap">${r.mapping.length?`<p>Check suggested codes. Use a unique new number to keep an account separate. The next step confirms the final destinations.</p>${fold('Control account guide','<p>1000 Chequing · 1100 Receivables · 1200 Inventory · 1300 Input tax · 2000 Payables · 2100 Tax payable · 2150 Credit card · 2200 Payroll due · 3100 Retained earnings</p>')}<div class="moveMap">${mappings}</div>`:note('No chart supplied. You can transfer records alone, or go back and include an Accounts file.')}
 <footer>${button('Source','Back to files')}<button type="submit" class="btn primary">Check balances</button></footer></form>`,true)
}
function result(r){
 const stats=[[r.sources.length,'Files'],[r.posted,'Opening lines'],[r.counts['Open items']||0,'Unpaid items'],[r.employees.length,'Employee records']]
 return `<div class="moveStats">${stats.map(([v,k])=>`<div><b>${v}</b>${k}</div>`).join('')}</div>
 <div class="moveBox"><div><b>${h(r.name)}</b><p>Canadian dollars · ${h(r.cutoff)}</p></div><div><small>Debits</small><b>${dollars(r.debit)}</b></div><div><small>Credits</small><b>${dollars(r.credit)}</b></div></div>`+
 (r.checks.length?fold('Verified balances · '+r.checks.length+' match',table(['Account or detail','#Source','#Alder'],r.checks.map(([name,x,y])=>[h(name),dollars(x),dollars(y)])),true):note('Records only. No trial balance has been verified.'))+
 fold('Files and records',table(['Source','Type','#Rows'],r.sources.map(x=>[h(x.name),h(x.kind),x.rows])))+
 (r.mapping.length?fold('Final account mapping',table(['Source','Destination','Class'],r.mapping.map(a=>[h(a.source+' · '+a.name),h(a.code+' · '+a.label),h(a.kind)])),!r.checks.length):'')+
 (r.employees.length?fold('Employee review · '+r.pending+' need setup',table(['Number','Name','Status','Hired','Cycle'],r.employees.map(x=>x.map(h)))+(r.counts['Payroll history']?table(['#Gross','#Withheld','#Employer','#Take-home'],[r.payroll.map(dollars)]):''),r.pending>0):'')+
 `<h3>What to review</h3><ul class="moveNotes">${r.notes.map(t=>'<li>'+h(t)+'</li>').join('')}</ul>`
}
function verify(r){
 preview=r
 modal('Review the new company',progress(2)+result(r)+
 `<form id="moveVerify"><label class="check"><input type="checkbox" required>I checked the mapping, totals and limitations. Create a separate company using only fictional data.</label>
 <footer>${button('Map','Back to accounts')}<button type="submit" class="btn primary">Transfer my business</button></footer></form>`,true)
}
function browse(){
 const key=$('#moveKind').value,term=$('#moveQuery').value.toLowerCase()
 const group=record.archive[key].filter(r=>r.join(' ').toLowerCase().includes(term))
 const headers={'Accounts':'Code,Account,Type,Class,Currency,GIFI','Project':'Project,Start','Inventory':'Item,Name,Type,Unit,Price,Preferred,Asset,Revenue,Expense,Variance','Employees':'Name,Street,Unit,City,Region,Postal,Phone,Mobile,Removed,Removed,Hired,Tax area,Periods'}
 const labels=(headers[key]||reference.templates[key]||'Name,Contact,Street,Unit,City,Province,Country,Postal,Phone,Mobile,Fax,Email,Website,Currency,Type').split(',')
 const i=Number($('#movePage').value)
 $('#moveRecords').innerHTML=table(labels,group.slice(i,i+40).map(r=>r.map(h)))+
 `<div class="spread">${i?button('Page','Previous','link',i-40):'<span></span>'}${group.length?i+1:0}–${Math.min(group.length,i+40)} of ${group.length}${group.length>i+40?button('Page','Next','link',i+40):'<span></span>'}</div>`
}
async function report(done=false){
 const [sample,details]=await Promise.all([api('transferExample'),api('transferReport')])
 reference=sample
 record=details
 const open=evt('Transfer employee').filter(x=>!evt('Transfer linked').some(e=>e.parent===x.id))
 modal(done?'Transfer complete':'Transfer record',`<div class="moveBox"><div><b>${done?'New company created':'Original import summary'}</b><p>Backup in Books · ${h(record.backup)}</p></div>${button('Save','Save report')}</div>`+
 (open.length?fold('Finish employee setup',open.map(x=>button('Person',x.data.name,'outline small',x.id)).join(''),true):'')+
 result(record.detail)+fold('Browse source records',`<div class="fields">${select('kind','Record type',Object.keys(record.archive),'Journal history','id="moveKind"')+input('filter','Find in these records','','search','id="moveQuery" data-opt')}</div><input type="hidden" id="movePage" value="0"><div id="moveRecords"></div>`,true)+
 (record.canUndo?fold('Undo this transfer',`<p>Archive this untouched company and keep its audit history. Source files and other books stay intact. Any new work disables undo.</p><form id="moveUndo">${input('confirm','Type UNDO')}<footer><button class="btn outline" type="submit">Archive transferred company</button></footer></form>`):note('This company changed after the transfer. Undo is disabled to protect new work.'))+
 `<footer>${button('Finish','Open company','primary')}</footer>`,true)
 for(const id of ['#moveKind','#moveQuery'])$(id).oninput=()=>{$('#movePage').value='0';browse()}
 browse()
}
export async function moveAction(a,v,el,reload,edit){
 if(a==='moveStart'){
  reference=await api('transferExample')
  data={files:[],name:'',cutoff:iso(),region:'AB',dateOrder:'ymd',structure:'Corporation',framework:'ASPE',city:'',fiscal:'1',mapping:{}}
  source()
 }else if(a==='moveExample'){
  data={...data,name:'Willow Rim Cycles',cutoff:'2026-11-30',city:'Edmonton',structure:'Corporation',region:'AB',fiscal:'1',files:[...reference.files],mapping:{}}
  await map()
 }else if(a==='moveGuide'){capture();guide()}
 else if(a==='moveSource')source()
 else if(a==='moveMap')await map()
 else if(a==='moveTemplate'){const f=reference.files[v];download(f.text,'Example-'+f.name,'text/csv;charset=utf-8')}
 else if(a==='moveClear'||a==='moveRemove'){
  if(a==='moveClear')data.files=[];else data.files.splice(+v,1)
  data.mapping={};fileList()
 }else if(a==='moveNative'){
  capture()
  if(!$('#moveAuth')?.checked)throw Error('Confirm you are using an authorized, read-only connection to fictional data first.')
  el.textContent='Waiting for Windows…'
  try{
   const r=await api('sageReader')
   if(!$('#moveStart'))return
   data.files.push(...r.files);data.mapping={};fileList()
   $('#moveReaderStatus').textContent=r.message
  }finally{el.textContent='Read a Windows Sage connection'}
 }else if(a==='moveReport')await report()
 else if(a==='movePage'){$('#movePage').value=v;browse()}
 else if(a==='moveFinish'){$('#dialog').close();toast('Open the transfer record again from Overview.')}
 else if(a==='moveSave'){
  const r=record.detail
  const html='<!doctype html><meta charset="utf-8"><title>Alder transfer record</title><style>body{font:16px/1.5 system-ui;color:#153e35;margin:4%;max-width:950px}td,th{padding:6px;text-align:left;border-bottom:1px solid #cdd}table{width:100%}summary{font-weight:bold;margin-top:16px}.moveBox,.moveStats{display:flex;justify-content:space-between}b{display:block}p{overflow-wrap:anywhere}</style><h1>Alder 0.5.0 · Transfer record</h1><p>Fictional evaluation · '+h(record.backup)+' · '+h(record.fingerprint)+'</p>'+result(r).replaceAll('<details ','<details open ')
  download(html,'Alder-transfer-'+r.cutoff+'.html','text/html')
 }else if(a==='movePerson'){
  const p=evt('Transfer employee').find(x=>x.id==v)
  if(!p)throw Error('Reopen the transfer record.')
  edit('employee','')
  const form=$('dialog form'),d=p.data,n=d.name.includes(',')?d.name.split(',').map(x=>x.trim()).reverse():d.name.split(/ (?=[^ ]+$)/)
  for(const [key,value] of Object.entries({...d,first:n[0],last:n[1],cycle:{52:'Weekly',26:'Biweekly',24:'Twice monthly',12:'Monthly'}[d.frequency]})){
   const input=form.elements[key]
   if(input&&value)input.value=value
  }
  form.insertAdjacentHTML('beforeend','<input type="hidden" name="fromTransfer" value="'+p.id+'">')
 }else throw Error('Choose a transfer action.')
}
export async function moveSubmit(el,reload){
 if(el.matches('#moveStart')){capture();return map()}
 if(el.matches('#moveMap')){
  data.mapping=Object.fromEntries(all('[data-source]',el).map(x=>[x.dataset.source,x.value.trim()]))
  return verify(await api('transferCheck',data))
 }
 if(el.matches('#moveVerify')){
  const r=await api('transferApply',{...data,verified:'yes',token:preview.token})
  const end=preview.cutoff
  $('#dialog').close()
  await reload(r.book,true)
  if(S.start>end||S.end<end){S.end=end;S.start=end.slice(0,4)+'-01-01';S.range='custom';await reload(r.book)}
  return report(true)
 }
 if(el.matches('#moveUndo')){
  await api('transferUndo',{confirm:el.elements.confirm.value})
  $('#dialog').close();await reload(null);toast('Transfer archived. Other books are unchanged.')
 }
}
document.addEventListener('change',e=>{
 if(e.target.id==='moveFiles'){
  const files=Array.from(e.target.files);e.target.value=''
  addFiles(files).catch(showError)
 }
})
$('#dialog').addEventListener('close',()=>{if(!$('#dialog').open)data=preview=record=null})
