import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {auth,shell} from './overview.js'
import {page,reportData} from './pages.js'
import {openForm,journalLine,component,values,updateDifference} from './forms.js'

const dialog=$('#dialog')
const close=()=>{dialog.close();dialog.innerHTML='';S.preview=null}
function resetFilters(){
 Object.assign(S,{filter:'All',tab:'Journal',query:'',account:'',sort:null,direction:1})
}
function render(){
 $('#app').innerHTML=S.session.user?shell(S.data?page():center()):auth(S.session.setup)
 document.title=(S.data?S.page+' · '+S.data.book.name+' · ':'')+'Alder Books'
}
function go(where,account=''){
 close()
 resetFilters()
 if(where==='Reports')S.account=account
 S.page=where
 render()
 window.scrollTo(0,0)
 $('#main')?.focus({preventScroll:true})
}
function report(name,k=''){
 S.report=name
 go('Reports',k)
}
async function reload(id=S.id){
 const session=await api('session')
 if(!session.user){
  sessionStorage.clear();S.data=null;S.id=null;S.session=session;S.page='Overview';close();render();return
 }
 const saved=Number(sessionStorage.getItem('alder-book-'+session.user.id))
 const selected=session.books.find(b=>b.id===(id||saved))||session.books[0]
 const change=selected?.id!==S.id
 if(change){
  resetFilters()
  S.page='Overview';S.assistant=false;S.lesson=1;S.bank=null;S.report='Income statement'
  pickRange('six')
 }
 const data=selected?await api('state',{book:selected.id,start:S.start,end:S.end}):null
 S.session=session
 S.id=selected?.id??null
 S.data=data
 if(S.id)sessionStorage.setItem('alder-book-'+session.user.id,String(S.id))
 S.locale=sessionStorage.getItem('alder-locale')||(S.data?.book.country==='US'?'en-US':'en-CA')
 close()
 render()
 if(change)window.scrollTo(0,0)
}
function entriesTable(lines){
 return table(['Account','#Debit','#Credit'],lines.map(l=>[h(l.code+' · '+(l.name||ac(l.code).name)),l.amount>0?cash(l.amount):'—',l.amount<0?cash(-BigInt(l.amount)):'—']))
}
function entry(id){
 const ls=S.data.lines.filter(l=>l.journal==id),l=ls[0],b=S.data.book
 const reversed=S.data.lines.find(x=>x.reversal==id)
 const reviewed=evt('Review').find(x=>x.journal==id)
 const source=S.data.events.find(e=>e.journal==id&&!['Review','File'].includes(e.kind))
 const files=evt('File').filter(e=>e.journal==id)
 const allowReverse=['Journal','Opening','Adjustment','Accrual','Prepayment','Expense'].includes(l.kind)&&!reversed
 modal('Journal J'+id,`<p class="caption">${date(l.day,true)} · ${h(l.author)} · ${b.currency} · ${h(l.kind)}</p><h3>${h(l.memo)}</h3>
 ${entriesTable(ls)}${l.tag?`<p>Dimension · ${h(l.tag)}</p>`:''}
 ${l.reversal?'Reverses '+lineLink(l.reversal):reversed?'Reversed by '+lineLink(reversed.journal):''}
 ${source?`<details><summary>Source record · ${h(source.ref)}</summary><pre>${h(JSON.stringify(source.data,null,2))}</pre><small>Amounts are in minor units.</small></details>`:''}
 ${reviewed?note('Reviewed · '+reviewed.data.note):''}
 <div class="row">${files.map(e=>btn('download',e.data.name+' v'+e.data.version,'Paperclip','link',e.id)).join('')}</div>
 <footer>${can()?btn('upload','Attach','Paperclip','outline',id):''}
 ${senior()&&!reviewed&&S.session.user.name!==l.author?btn('review','Review','Check','outline',id):''}
 ${can()&&allowReverse?btn('reverse','Reverse','RotateCcw','outline',id):''}
 ${source&&['Invoice','Bill','Expense'].includes(source.kind)?btn('document','Document','FileText','outline',source.id):''}
 ${btn('print','Print','Printer','outline')}</footer>`,true)
}
function documentView(id){
 const e=eventBy(id),d=e.data,b=S.data.book
 const related=S.data.events.filter(x=>x.parent==id&&['Payment','Credit'].includes(x.kind))
 const open=e.kind==='Expense'?0n:BigInt(d.gross)-totals(related,x=>x.data.original)
 const cur=x=>cash(x,d.currency)
 modal(e.kind+' '+e.ref,`<div class="paper"><div class="spread"><h2>${h(b.name)}</h2>${badge(d.currency)}</div>
 <p>${h(d.name)}<br>${h(eventBy(d.contact).data.address)}</p>
 <p>Issued ${date(e.day,true)} ${e.kind!=='Expense'?' · Due '+date(d.due,true):''}</p>
 ${table(['Description','#Amount'],[[h(d.memo),cur(d.net)],...d.treatment.parts.map(x=>[h(x.type+' '+x.rate+'%'),cur(x.amount)]),['Total due at issue',cur(d.gross)]])}
 <p>${h(d.treatment.treatment)} · ${h(d.treatment.evidence)}</p>
 ${d.currency!==b.currency?`<p>Functional value ${cash(d.carrying)} ${b.currency} at ${h(d.rate)} · ${h(d.quote)}</p>`:''}
 <div class="spread">${lineLink(e.journal)}<strong>Outstanding &nbsp; ${cur(open)}</strong></div>
 ${related.length?table(['Date','Type','Journal','#Amount'],related.map(x=>[date(x.day,true),h(x.kind),lineLink(x.journal),cur(x.data.original)])):''}</div>
 <footer>${btn('print','Print / PDF','Printer','outline')}${can()&&open>0n&&!related.length?btn('credit','Full credit','','outline',id):''}
 ${can()&&open>0n&&S.data.documents.some(x=>x.id==id)?btn('settle',e.kind==='Invoice'?'Receive payment':'Record payment','Plus','primary',id):''}</footer>`,true)
}
function searchRecords(q){
 const term=q.toLowerCase()
 const results=[...S.data.accounts.map(a=>[a.code+' · '+a.name,'accountDetail',a.code]),
 ...S.data.events.filter(e=>['Bill','Invoice','Expense'].includes(e.kind)).map(e=>[e.ref+' · '+e.data.name+' · '+e.data.memo,'document',e.id]),
 ...S.data.events.filter(e=>['Customer','Supplier'].includes(e.kind)).map(e=>[e.kind+' · '+e.ref,'statement',e.id]),
 ...new Map(S.data.lines.map(l=>[l.journal,['J'+l.journal+' · '+l.memo,'entry',l.journal]])).values()]
 $('#results').innerHTML=results.filter(([name])=>name.toLowerCase().includes(term)).slice(0,30).map(([label,a,v])=>btn(a,label,'ArrowUpRight','result',v)).join('')||empty('No results in this company.')
}
function exportCSV(){
 const r=reportData()
 const esc=x=>'"'+String(x).replaceAll('"','""')+'"'
 const rows=r.rows.map(row=>row.map((v,i)=>S.data.moneyColumns.includes(r.columns[i])?minor(v):
 typeof v==='string'&&/^[\s]*[=+\-@]/.test(v)?"'"+v:v))
 const lines=[[S.data.book.name.replace(/^([=+\-@])/,"'$1"),S.report,S.start,S.end,S.data.book.currency],r.columns,...rows]
 download('\ufeff'+lines.map(r=>r.map(esc).join(',')).join('\r\n'),S.report+'-'+S.end+'.csv','text/csv;charset=utf-8')
}
function ruleView(id){
 const e=eventBy(id),d=e.data,a=evt('Approval').find(x=>x.parent==id)
 modal(e.ref,`<p>${h(d.country+' · '+d.region+' · '+d.scope+' · '+d.entity)}</p><p>Effective ${e.day} to ${d.end||'open'} · Checked ${d.verified}</p>
 ${table(['Component','#Rate'],d.components.map(x=>[h(x.type),h(x.rate)+'%']))}
 <p class="wrap">${h(d.source)}</p>${a?note('Approved '+a.day+' · user '+a.actor):senior()?btn('approve','Review & approve','Check','primary',e.id):badge('Pending')}`)
}
function selectBooks(){
 modal('Your businesses',`<div class="results">${S.session.books.map(b=>btn('choose',b.name+' · '+b.country+' / '+b.currency+' · '+(b.practice?'Practice':b.role),b.practice?'GraduationCap':'Building2','result '+(b.id===S.id?'selected':''),b.id)).join('')}</div><footer>${btn('practice','New practice','GraduationCap','outline')}${btn('create','New business','Plus','primary')}</footer>`)
}
function views(items){
 const key='report-views-'+S.session.user.id+'-'+S.id
 if(items)sessionStorage.setItem(key,JSON.stringify(items))
 return JSON.parse(sessionStorage.getItem(key)||'[]')
}
async function action(a,v,el){
 switch(a){
 case 'close':close();break
 case 'menu':$('.layout').classList.toggle('open');break
 case 'go':go(v);break
 case 'tab':case 'filter':S[a]=v;S.query='';render();break
 case 'assistant':S.assistant=!S.assistant;render();break
 case 'savedReports':{
  const saved=views()
  modal('Report views',note('Session only. Views store the selected report, filters and dates in this tab.')+
  saved.map((item,i)=>'<div class="spread">'+btn('applyView',item.report+' · '+item.start+' – '+item.end+' '+item.query,'FileText','result',i)+square('forgetView','Trash2','Remove view',i)+'</div>').join('')+
  '<footer>'+btn('saveView','Save current view','Plus','primary')+'</footer>');break}
 case 'saveView':{
  const {report,query,account,start,end,sort,direction}=S
  views([...views(),{report,query,account,start,end,sort,direction}]);close();toast('Saved in this tab');break}
 case 'applyView':Object.assign(S,views()[+v],{range:'custom'});await reload();break
 case 'forgetView':views(views().filter((x,i)=>i!==+v));await action('savedReports');break
 case 'report':report(v);break
 case 'accountDetail':report('General ledger',v);break
 case 'sort':S.direction=S.sort===+v?-S.direction:1;S.sort=+v;render();break
 case 'statement':S.report='Party statements';go('Reports');S.query=eventBy(v).ref;render();break
 case 'period':await openForm(a,v);break
 case 'preset':pickRange(v);await reload();break
 case 'new':modal('New entry',cards([['journal','Journal entry','Opening or adjustment','NotebookPen'],['issue','Invoice','Bill a customer','FileText','Invoice'],['issue','Supplier bill','Record an amount owed','ReceiptText','Bill'],['issue','Paid expense','Bank, cash or card','Wallet','Expense'],['contact','Customer','Add a customer','UsersRound','Customer'],['contact','Supplier','Add a supplier','Building2','Supplier']]),true);break
 case 'switch':selectBooks();break
 case 'choose':await reload(+v);break
 case 'logout':await api('logout');sessionStorage.clear();await reload();break
 case 'search':modal('Search this company','<input type="search" autofocus aria-label="Find records" placeholder="Journal, account, party or reference" id="global"><div id="results" class="results"></div>');searchRecords('');$('#global').focus();break
 case 'entry':entry(v);break
 case 'document':documentView(v);break
 case 'ruleview':ruleView(v);break
 case 'print':window.print();break
 case 'export':exportCSV();break
 case 'download':{const file=await api('download',{id:v});download(Uint8Array.from(atob(file.bytes),x=>x.charCodeAt(0)),file.name,'application/octet-stream');break}
 case 'addLine':$('#lines').insertAdjacentHTML('beforeend',journalLine());break
 case 'addComponent':$('#components').insertAdjacentHTML('beforeend',component());break
 case 'removeLine':el.parentElement.remove();if($('#lines'))updateDifference();break
 case 'lesson':S.lesson=+v;render();break
 case 'answer':{
  const [id,answer]=v.split('-')
  await commit({action:'answer',id,answer,request:crypto.randomUUID(),book:S.id},false);break}
 case 'back':$('#confirm').remove();$('form',dialog).hidden=false;S.preview=null;break
 case 'commit':await commit(S.preview);break
 default:await openForm(a,v)
 }
}
async function commit(p,notify=true){
 const result=await api(p.action,p)
 if(p.action==='account')S.tab='Chart of accounts'
 if(p.action==='import')S.bank=p.bank
 if(p.action==='reset')S.lesson=1
 await reload(result.book||S.id)
 if(notify)toast(['import','journalImport'].includes(p.action)?result.added+' records imported':result.signedOut?'Sign in again to continue.':'Saved successfully')
}
async function submit(el){
 const a=el.dataset.action,fields=await values(el)
 if(['login','setup'].includes(a)){
  if(a==='setup'&&fields.password!==fields.repeat)throw new Error('Passphrases do not match.')
  await api(a,fields);await reload();return
 }
 if(a==='range'){
  if(fields.start>fields.end||fields.start<'1900-01-01'||fields.end>'9998-12-31')throw new Error('Choose dates in order, from 1900 through 9998.')
  Object.assign(S,{...fields,range:'custom'});await reload();return
 }
 const p={...fields,action:a,book:S.id,request:el.dataset.key}
 if(a==='combine'){
  const r=await api(a,fields)
  modal('Combined trial balance',note(S.data.book.name+' + '+r.name+' · '+fields.end+' · Debit positive. '+r.pairs+' matched advances eliminated. Other intercompany activity and ownership adjustments require separate review.')+
   table(['Code','Account','#First','#Second','#Eliminate','#Combined'],r.rows.map(([code,name,...values])=>[h(code),h(name),...values.map(x=>cash(x))]))+
   '<footer>'+btn('print','Print / PDF','Printer','outline')+'</footer>',true);return
 }
 if(a==='preview'||a==='journalPreview'){
  const result=await api(a,fields)
  p.action=a==='preview'?'import':'journalImport'
  confirmPanel(el,p,table(['Date','Reference','Description','#Amount','Status'],result.rows.map(r=>[r.day,h(r.ref),h(r.memo),cash(r.amount),r.duplicate?badge('Skip duplicate','gold'):badge('New','green')])), a==='preview'?'Import new rows':'Post new journals')
 }else if(['journal','issue','credit','settle','reverse','payroll','remit','receive','consume','asset','depreciate','borrow','repay','yearclose','advance','taxpayment'].includes(a)){
  const {lines,revision,otherLines}=await api('simulate',{command:p})
  confirmPanel(el,{...p,revision},`<p>${h(S.data.book.name)} · ${h(S.data.book.currency)} · ${lines[0].day}</p><h3>${h(lines[0].memo)}</h3>${entriesTable(lines)}${otherLines.length?'<h3>'+h(S.session.books.find(x=>x.id==p.other).name)+'</h3>'+entriesTable(otherLines):''}${note('Confirm the accounts and amounts. Posted entries are permanent.') }`,'Post entry')
 }else await commit(p)
}
function confirmPanel(el,p,html,label){
 el.hidden=true;S.preview=p
 el.insertAdjacentHTML('afterend',`<div id="confirm">${html}<footer>${btn('back','Back','ArrowLeft','outline')}${btn('commit',label,'Check','primary')}</footer></div>`)
 dialog.scrollTop=0
 $('#confirm button').focus()
}
async function run(fn){
 if(S.busy)return
 S.busy=true
 all('.error').forEach(x=>x.hidden=true)
 try{await fn()}catch(e){error(e)}finally{S.busy=false}
}
document.addEventListener('click',e=>{
 const el=e.target.closest('[data-act]')
 if(el)run(()=>action(el.dataset.act,el.dataset.val,el))
})
document.addEventListener('submit',e=>{e.preventDefault();run(()=>submit(e.target))})
document.addEventListener('input',e=>{
 const t=e.target
 if(t.id==='query'){const pos=t.selectionStart;S.query=t.value;render();const target=$('#query');target.focus();target.setSelectionRange(pos,pos)}
 if(t.id==='global')searchRecords(t.value)
 if(t.closest('.jline'))updateDifference()
})
document.addEventListener('change',e=>run(async()=>{
 const t=e.target,v=t.value
 if(t.name==='country'){
  $('[name=region]').innerHTML=opts(S.session.regions[v])
  $('[name=framework]').innerHTML=opts(S.session.frameworks[v])
  $('[name=currency]').value=v==='CA'?'CAD':'USD'
  $('[name=structure]').value=v==='CA'?'Corporation':'LLC'
 }
 if(t.name==='currency'&&$('.fx')){
  $('.fx').hidden=v===S.data.book.currency
  if($('.fx').hidden)all('.fx input').forEach(x=>x.value='')
 }
 if(t.id==='report')report(v)
 if(t.id==='ledgerFilter'){S.account=v;render()}
 if(t.id==='bank'){S.bank=v;render()}
 if(t.id==='locale'){S.locale=v;sessionStorage.setItem('alder-locale',v);render()}
 if(t.id==='csvFile'&&t.files[0]){
  if(t.files[0].size>500000)throw new Error('Limit this import to 500 KB.')
  $('[name=csv]').value=await t.files[0].text()
 }
}))
document.addEventListener('keydown',e=>{
 if(dialog.open||!S.data)return
 if(e.ctrlKey&&e.key.toLowerCase()==='k'){e.preventDefault();run(()=>action('search'))}
 if(e.altKey&&e.key.toLowerCase()==='j'&&can()){e.preventDefault();run(()=>openForm('journal'))}
 if(e.key==='Escape')$('.layout')?.classList.remove('open')
})
pickRange('six')
reload().catch(e=>{$('#app').innerHTML=`<main><h1>Cannot load Alder</h1>${note(e.message)}</main>`})

