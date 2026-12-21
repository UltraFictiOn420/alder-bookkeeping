import './paper.js'
import {correctionForm} from './correct.js'
import {moveAction,moveSubmit} from './move.js'
import {saveIdentity,compareIdentity} from './copies.js'
import {pickLines} from './matching.js'
import {chooseCompany,step} from './study.js'
import {nextPeriod,changeExample,exampleEntry} from './training.js'
import {fixShift,chargeSheet} from './guard.js'
import {protect,resumeWork,storeWork,askRemoval,workKey,reviewCell,decisions} from './work.js'
import {closeForm,inspectClose,reviewBank,recoverTime,advanceForm} from './guard.js'
import {laterActivity,duplicateBill,eligible,receiptForm} from './settlement.js'
import {documentView} from './document.js'
import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {auth,shell} from './overview.js'
import {page,reportData} from './pages.js'
import {commerceAction,itemTable,updateTotal,statementView} from './commerce.js'
import {openForm,issue,journalLine,component,values,updateDifference} from './forms.js'

import {craAction,craInput,rateDone,automaticCheck,importTable} from './cra.js'
import {chequeAction,chequeInput,chequeDone} from './cheques.js'
import {staffAction,payPreview,refreshPay} from './staff.js'
import {explainForm,showGuide,jumpTarget,revealField} from './help.js'
import {clearFind,openFind,searchRecords,recordView,sourceData,findKeys,reportRow} from './find.js'
import {clearDraft,planAction,planPayload} from './plans.js'
const dialog=$('#dialog')
const close=()=>{clearDraft();dialog.close();dialog.innerHTML='';S.preview=null}
function resetFilters(){
 Object.assign(S,{filter:'All',tab:'Journal',query:'',account:'',sort:null,direction:1})
}
function render(){
 clearFind()
 $('#app').innerHTML=S.session.user?shell(S.data?page():center()):auth(S.session.setup)
 document.title=(S.data?S.page+' · '+S.data.book.name+' · ':'')+'Alder Books'
}
function toggleMenu(show){
 const layout=$('.layout'),drawer=$('#navigation'),trigger=$('.burger button')
 if(!layout||!drawer||!trigger)return
 layout.classList.toggle('open',show)
 trigger.setAttribute('aria-expanded',String(show))
 if(show)(drawer.querySelector('nav button.on')||drawer.querySelector('button'))?.focus()
 else trigger.focus()
}
function go(where,account='',filter='All'){
 close()
 resetFilters()
 S.filter=filter
 if(where==='Reports')S.account=account
 S.page=where
 S.bankRecovery=false
 render()
 window.scrollTo(0,0)
 $('#main')?.focus({preventScroll:true})
}
function report(name,k=''){
 S.report=name
 go('Reports',k)
}
async function reload(id=S.id,fullBook=null){
 const session=await api('session')
 if(!session.user){
  sessionStorage.clear();S.data=null;S.id=null;S.session=session;S.page='Overview';close();render();automaticCheck();return
 }
 const saved=Number(sessionStorage.getItem('alder-book-'+session.user.id))
 const selected=session.books.find(b=>b.id===(id||saved))||session.books[0]
 const change=selected?.id!==S.id
 if(change){
  resetFilters()
  S.page='Overview';S.assistant=false;S.lesson=1;S.bank=null;S.bankRecovery=false;S.chequeBank=null;S.report='Income statement'
  pickRange('six')
  S.desk=''
  if(selected?.practice){
   const d=new Date()
   S.start=iso(new Date(d.getFullYear(),d.getMonth()-6,1))
   S.end=iso(new Date(d.getFullYear(),d.getMonth(),Math.max(15,d.getDate())))
   S.range='custom'
  }
 }
 if(selected?.large&&change&&!fullBook){
  const {openWindow}=await import('./window.js')
  const options={book:selected.id,start:S.start,end:S.end,mode:'ledger',direction:'desc',page:1,term:''}
  const result=await api('ledgerWindow',options)
  close();clearFind()
  Object.assign(S,{session,id:null,data:null})
  sessionStorage.setItem('alder-book-'+session.user.id,String(selected.id))
  return openWindow(selected,options,result,(start,end)=>reload(selected.id,{start,end}))
 }
 if(fullBook?.start)Object.assign(S,{...fullBook,range:'custom'})
 let data=selected?await api('state',{book:selected.id,start:S.start,end:S.end}):null
 if(change&&data?.payday&&data.exercise){
  const last=data.payday.end.slice(0,7)===iso().slice(0,7)&&iso()>data.payday.end?iso():data.payday.end
  if(data.exercise.through!==S.start||last!==S.end){
   S.start=data.exercise.through;S.end=last
   data=await api('state',{book:selected.id,start:S.start,end:S.end})
  }
 }
 S.session=session
 S.id=selected?.id??null
 S.data=data
 if(data&&!data.reports[S.report])S.report='Income statement'
 if(S.id)sessionStorage.setItem('alder-book-'+session.user.id,String(S.id))
 S.locale=sessionStorage.getItem('alder-locale')||(S.data?.book.country==='US'?'en-US':'en-CA')
 close()
 render()
 automaticCheck()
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
 ${source?`<details><summary>Source record · ${h(source.ref)}</summary>${sourceData(source.data)}</details>`:''}
 ${reviewed?note('Reviewed · '+reviewed.data.note):''}
 <div class="row">${files.map(e=>btn('download',e.data.name+' v'+e.data.version,'Paperclip','link',e.id)).join('')}</div>
 <footer>${can()?btn('upload','Attach','Paperclip','outline',id):''}
 ${senior()&&!reviewed&&S.session.user.name!==l.author?btn('review','Review','Check','outline',id):''}
 ${can()&&allowReverse?btn('reverse','Reverse','RotateCcw','outline',id):''}
 ${source&&['Invoice','Bill','Expense'].includes(source.kind)?btn('document','Document','FileText','outline',source.id):''}
 ${btn('print','Print','Printer','outline')}</footer>`,true)
}
function exportCSV(){
 const r=reportData()
 const esc=x=>'"'+String(x).replaceAll('"','""')+'"'
 const rows=r.rows.map(row=>row.map((v,i)=>S.data.moneyColumns.includes(r.columns[i])?minor(v):
 typeof v==='string'&&/^[\s]*[=+\-@]/.test(v)?"'"+v:v))
 const lines=[[S.data.book.name.replace(/^([=+\-@])/,"'$1"),S.report,S.start,S.end,S.data.book.currency],
 ['Visible rows',rows.length,'Account '+(S.account||'all'),'Filter '+(S.query||'none'),'Order '+(S.sort==null?'default':r.columns[S.sort]+(S.direction===1?' ascending':' descending')),new Date().toISOString()],r.columns,...rows]
 download('\ufeff'+lines.map(r=>r.map(esc).join(',')).join('\r\n'),S.report+'-'+S.end+'.csv','text/csv;charset=utf-8')
}
function ruleView(id){
 const e=eventBy(id),d=e.data,a=evt('Approval').find(x=>x.parent==id)
 modal(e.ref,`<p>${h(d.country+' · '+d.region+' · '+d.scope+' · '+d.entity)}</p><p>Effective ${e.day} to ${d.end||'open'} · Checked ${d.verified}</p>
 ${table(['Component','#Rate'],d.components.map(x=>[h(x.type),h(x.rate)+'%']))}
 <p class="wrap">${h(d.source)}</p>${a?note('Approved '+a.day+' · user '+a.actor):senior()?btn('approve','Review & approve','Check','primary',e.id):badge('Pending')}`)
}
function selectBooks(){
 modal('Your businesses',`<div class="results">${S.session.books.map(b=>btn('choose',b.name+' · '+b.country+' / '+b.currency+' · '+(b.practice?'Practice #'+b.id:b.role),b.practice?'GraduationCap':'Building2','result '+(b.id===S.id?'selected':''),b.id)).join('')}</div><footer>${btn('moveStart','Import from Sage 50','Upload','outline')}${btn('practice','New practice','GraduationCap','outline')}${btn('create','New business','Plus','primary')}</footer>`)
}
function views(items){
 const key='report-views-'+S.session.user.id+'-'+S.id
 if(items)sessionStorage.setItem(key,JSON.stringify(items))
 return JSON.parse(sessionStorage.getItem(key)||'[]')
}
async function action(a,v,el){
 if(a.startsWith('move')&&a!=='movePayment')return moveAction(a,v,el,reload,staffAction)
 if(['adjustTrade','movePayment','credit','useCredit','swapMatches'].includes(a))return correctionForm(a,v)
 if(a==='settle'&&!eligible(v))return laterActivity(v)
 if(chequeAction(a,v)||await craAction(a,v))return
 if(planAction(a,v)||staffAction(a,v)||commerceAction(a,v,el,issue))return
 switch(a){
 case 'practice':chooseCompany();break
 case 'freshPractice':chooseCompany(S.data.book.config.classification);break
 case 'nextPeriod':nextPeriod();break
 case 'exampleEntry':await exampleEntry($('#sampleEntry').value,openForm,issue,commerceAction,updateDifference);break
 case 'practiceExample':await exampleEntry(v,openForm,issue,commerceAction,updateDifference);break
 case 'workshop':{
  if(S.page!=='Practice')go('Practice')
  $(v==='lessons'?'.learn':'.absteps')?.scrollIntoView({block:'start'})
  break
 }
 case 'practiceSettle':{
  if(!S.data.payday)throw Error('Open the current practice copy.')
  const x=S.data.exercise,day=x.current.slice(0,8)+'15'
  S.start=x.through;S.end=S.end>day?S.end:day;S.range='custom'
  await reload()
  const doc=S.data.documents.find(d=>d.id==v)
  if(!doc?.open||!eligible(v)){documentView(v);break}
  await openForm('settle',v)
  $('dialog [name=ref]').value='TRAIN-'+eventBy(v).ref+'-'+(evt('Payment').filter(e=>e.parent==v).length+1)
  $('dialog [name=day]').value=day
  break
 }
 case 'exerciseStep':await step(v,go,reload,openForm,report);break
 case 'chargeSheet':chargeSheet(v);break
 case 'correctTime':fixShift(v);break
 case 'lock':case 'yearclose':closeForm(a);break
 case 'refreshClose':{const [mode,day]=v.split('|');await reload();await inspectClose({mode,day});break}
 case 'changeCutoff':closeForm(...v.split('|'));break
 case 'recoverTime':recoverTime(v);break
 case 'advanceLeave':advanceForm(v);break
 case 'saveIdentity':await saveIdentity();break
 case 'compareIdentity':await compareIdentity();break
 case 'pickLines':pickLines(v);break
 case 'attachPurchase':{
  const saved=await storeWork(null,reload)
  receiptForm(v,saved);break}
 case 'purchaseReceipt':receiptForm(v);break
 case 'bankReview':reviewBank(v);break
 case 'goBank':S.bank=v;S.bankRecovery=false;go('Banking');break
 case 'toggleRecovery':S.bankRecovery=!S.bankRecovery;render();break
 case 'laterActivity':laterActivity(v);break
 case 'openBill':await storeWork(null,reload);documentView(v);break
 case 'close':if(!protect())close();break
 case 'keepWork':$('#workPrompt').remove();($('#confirm [data-act=back]')||$('dialog [name=ref]'))?.focus();break
 case 'dropChanges':close();break
 case 'storeWork':await storeWork(null,reload);break
 case 'removeWork':askRemoval(v);break
 case 'eraseWork':await storeWork(v,reload);break
 case 'resumeWork':await resumeWork(v,issue);break
 case 'menu':toggleMenu(!$('.layout').classList.contains('open'));break
 case 'attention':{
  if(v==='Banking'){
   const waiting=S.data.bankOpen.find(x=>!x.excluded)
   if(waiting)S.bank=waiting.bank
  }
  go(v,'',v==='Sales'?'Overdue':v==='Purchases'?'Open':'All')
  if(v==='Review')$('.openTasks')?.scrollIntoView({block:'center'})
  break}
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
 case 'applyView':if(!S.data.reports[views()[+v].report])throw Error('This report is no longer available.');Object.assign(S,views()[+v],{range:'custom'});await reload();break
 case 'forgetView':views(views().filter((x,i)=>i!==+v));await action('savedReports');break
 case 'report':report(v);break
 case 'accountDetail':report('General ledger',v);break
 case 'sort':S.direction=S.sort===+v?-S.direction:1;S.sort=+v;render();$(`[data-act="sort"][data-val="${v}"]`)?.focus({preventScroll:true});break
 case 'statement':statementView(v);break
 case 'statementPeriod':await openForm('period');$('dialog form').dataset.statement=v;break
 case 'period':await openForm(a,v);break
 case 'preset':{const id=$('dialog form').dataset.statement;pickRange(v);await reload();if(id)statementView(id);break}
 case 'new':modal('New entry',cards([['journal','Journal entry','Opening or adjustment','NotebookPen'],['issue','Invoice','Bill a customer','FileText','Invoice'],['issue','Supplier bill','Record an amount owed','ReceiptText','Bill'],['issue','Paid expense','Bank, cash or card','Wallet','Expense'],['contact','Customer','Add a customer','UsersRound','Customer'],['contact','Supplier','Add a supplier','Building2','Supplier'],...(S.data.staffAccess?[['employee','Employee','Profile and pay terms','UsersRound'],['hours','Record time','Submit a work day','CalendarDays'],['payRun','Run payroll','Review individual pay','HandCoins']]:[])]),true);break
 case 'switch':selectBooks();break
 case 'choose':await reload(+v);break
 case 'logout':await api('logout');sessionStorage.clear();await reload();break
 case 'search':openFind();break
 case 'record':recordView(v);break
 case 'guide':showGuide(v);break
 case 'fieldJump':{const [act,val,key]=jumpTarget(v);await action(act,val);revealField(key);break}
 case 'tips':explainForm();break
 case 'helpFilter':S.filter=v;render();break
 case 'reportRow':reportRow(v);break
 case 'findCategory':case 'more':searchRecords($('#global').value,v||'more');$('#global').focus();break
 case 'bankView':S.bank=v;go('Banking');break
 case 'section':{const [page,tab]=v.split('/');go(page);S.tab=tab;render();break}
 case 'auditView':{
  const x=S.data.audit.find(t=>t.id==v)
  const src=String(x.detail).match(/^#(\d+)\b/),journal=String(x.detail).match(/\bJ(\d+)\b/)
  modal('Audit trail · '+x.action,sourceData(x)+'<footer>'+(src&&eventBy(src[1])?btn('record','Source record','','outline',src[1]):'')+(journal&&S.data.lines.some(l=>l.journal==journal[1])?lineLink(journal[1]):'')+btn('section','Audit trail','','primary','Accounting/Audit trail')+'</footer>');break}
 case 'entry':entry(v);break
 case 'document':documentView(v);break
 case 'ruleview':ruleView(v);break
 case 'print':window.print();break
 case 'export':exportCSV();break
 case 'workbook':modal('Export an Excel workbook',note('Includes complete report rows for the current dates, before search filters or sorting. Choose CSV for a filtered view. The full workbook includes all available reports, including any employee reports you can access. Store the download securely.')+`<p>${h(S.data.book.name)} · ${date(S.start,true)} – ${date(S.end,true)}</p><div class="row">${btn('xlsx','Current report','Download','primary',S.report)}${btn('xlsx','All '+Object.keys(S.data.reports).length+' reports','Download','outline','all')}</div>`);break
 case 'xlsx':{const file=await api('workbook',{report:v,start:S.start,end:S.end});download(Uint8Array.from(atob(file.bytes),x=>x.charCodeAt(0)),file.name,'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');close();break}
 case 'download':{const file=await api('download',{id:v});download(Uint8Array.from(atob(file.bytes),x=>x.charCodeAt(0)),file.name,'application/octet-stream');break}
 case 'addLine':$('#lines').insertAdjacentHTML('beforeend',journalLine());break
 case 'addComponent':$('#components').insertAdjacentHTML('beforeend',component());break
 case 'removeLine':el.parentElement.remove();if($('#lines'))updateDifference();break
 case 'lesson':S.lesson=+v;go('Practice');$('.learn')?.scrollIntoView({block:'start'});break
 case 'answer':{
  const [id,answer]=v.split('-')
  await commit({action:'answer',id,answer,request:crypto.randomUUID(),book:S.id},false);break}
 case 'back':$('#confirm').remove();$('form',dialog).hidden=false;S.preview=null;break
 case 'commit':await commit(decisions(S.preview));break
 default:await openForm(a,v)
 }
}
async function commit(p,notify=true){
 const result=await api(p.action,p)
 if(p.action==='issue'&&p.workId){S.page=p.kind==='Invoice'?'Sales':'Purchases';resetFilters();if(p.kind==='Expense')S.filter='Expenses'}
 if(p.action==='scheduleCharges'){S.page='Review';resetFilters()}
 if(p.action==='employee'){S.page='Employees';resetFilters()}
 if(['hours','timeDecision','recoverTime','correctTime','withdrawTime'].includes(p.action)){S.page='Employees';resetFilters();S.tab='Timesheets'}
 if(['payRun','cancelRun'].includes(p.action)){S.page='Payroll';resetFilters()}
 if(['savePlan','postPlan','skipPlan','stopPlan'].includes(p.action)){S.page='Accounting';resetFilters();S.tab='Drafts & recurring'}
 if(p.action==='account')S.tab='Chart of accounts'
 if(p.action==='import')S.bank=p.bank
 if(['bankReview','recoverBank','import','reconcile'].includes(p.action))S.bankRecovery=false
 if(p.action==='reset')S.lesson=1
 if(S.data?.payday&&p.day&&p.day>S.end&&['depreciate','repay','budget','issue','journal','receive','consume','remit','taxpayment'].includes(p.action)){S.end=p.day;S.range='custom'}
 if(p.action==='practiceNext'||p.action==='payRun'&&S.data?.payday){
  S.start=S.data.exercise.through;S.range='custom'
  const end=p.day||S.data.payday.nextEnd
  if(end>S.end)S.end=end
  S.page='Payroll';resetFilters()
 }
 if(['issueCheques','chequeState'].includes(p.action)){S.page='Cheques';S.tab='Register';S.query=''}
 await reload(result.book||S.id)
 if(p.action==='advanceLeave')staffAction('personTab',eventBy(p.id).parent+'|Time & leave')
 if(p.action==='taxSetup')staffAction('personTab',p.id+'|Pay & tax')
 rateDone(p.action);chequeDone(p,result)
 if(['employee','staffNote','leave','personnelFile'].includes(p.action))staffAction('personTab',(p.id||result.event)+'|'+({staffNote:'Files & notes',personnelFile:'Files & notes',leave:'Time & leave'}[p.action]||'Profile'))
 if(p.action==='payRun')staffAction('batch',result.event)
 if(p.action==='order')commerceAction('orderView',result.event)
 if(p.action==='changeContact')commerceAction('contactView',p.id)
 if(p.action==='issue'&&p.order)documentView(result.event)
 if(p.action==='purchaseReceipt'){
  documentView(result.document);toast('Receipt attached to J'+result.journal+' · no new posting');return
 }
 if(p.action==='fieldExercise'){toast(result.correct?'Correct. Your result is in Practice.':'Check the hint and try again.');return}
 if(notify)toast(['import','journalImport'].includes(p.action)?p.action==='import'?result.sourceRows+' rows · '+result.added+' added · '+result.duplicates+' duplicates · '+result.excluded+' excluded':result.added+' records imported':result.signedOut?'Sign in again to continue.':'Saved successfully')
}
async function submit(el){
 if(el.matches('#moveStart,#moveMap,#moveVerify,#moveUndo'))return moveSubmit(el,reload)
 const a=el.dataset.action,fields=await values(el)
 if(a==='swapMatches'){
  for(const [i,key] of ['first','second'].entries()){
   const [row,line]=fields[key].split('/')
   fields[key]=row;fields['line'+i]=line
  }
 }
 if(a==='reviewCutoff')return inspectClose(fields)
 if(a==='issue'&&await duplicateBill(el,fields))return
 if(a==='rateImport')return importTable(el)
 craInput(el,fields);chequeInput(el,fields)
 if(['login','setup'].includes(a)){
  if(a==='setup'&&fields.password!==fields.repeat)throw new Error('Passphrases do not match.')
  await api(a,fields);await reload();return
 }
 if(a==='range'){
  if(fields.start>fields.end||fields.start<'1900-01-01'||fields.end>'9998-12-31')throw new Error('Choose dates in order, from 1900 through 9998.')
  Object.assign(S,{...fields,range:'custom'});await reload();if(el.dataset.statement)statementView(el.dataset.statement);return
 }
 const p={...fields,action:a,book:S.id,request:el.dataset.key}
 if(a==='issue'||a==='journal')Object.assign(p,workKey(el))
 if(a==='savePlan')p.payload=planPayload()
 if(a==='combine'){
  const r=await api(a,fields)
  modal('Combined trial balance',note(S.data.book.name+' + '+r.name+' · '+fields.end+' · Debit positive. '+r.pairs+' matched advances eliminated. Other intercompany activity and ownership adjustments require separate review.')+
   table(['Code','Account','#First','#Second','#Eliminate','#Combined'],r.rows.map(([code,name,...values])=>[h(code),h(name),...values.map(x=>cash(x))]))+
   '<footer>'+btn('print','Print / PDF','Printer','outline')+'</footer>',true);return
 }
 if(a==='preview'||a==='journalPreview'){
  const result=await api(a,fields)
  p.action=a==='preview'?'import':'journalImport'
  confirmPanel(el,p,table(['Date','Reference','Description','#Amount','Status'],result.rows.map(r=>[r.day,h(r.ref),h(r.memo),cash(r.amount),reviewCell(r)])), a==='preview'?'Import new rows':'Post new journals')
 }else if(['journal','issue','credit','useCredit','settle','reverse','transfer','postPlan','payRun','cancelRun','payroll','remit','receive','consume','asset','depreciate','borrow','repay','yearclose','advance','taxpayment'].includes(a)){
  const {lines,revision,otherLines,eventRevision,details,summary}=await api('simulate',{command:p})
  confirmPanel(el,{...p,revision,eventRevision},payPreview(details,summary)+`<p>${h(S.data.book.name)} · ${h(S.data.book.currency)} · ${lines[0].day}</p><h3>${h(lines[0].memo)}</h3>${entriesTable(lines)}${otherLines.length?'<h3>'+h(S.session.books.find(x=>x.id==p.other).name)+'</h3>'+entriesTable(otherLines):''}${note('Confirm the accounts and amounts. Posted entries are permanent.') }`,'Post entry')
 }else await commit(p)
}
function confirmPanel(el,p,html,label){
 el.hidden=true;S.preview=p
 el.insertAdjacentHTML('afterend',`<div id="confirm">${html}<footer>${btn('back','Back','ArrowLeft','outline')}${['journal','issue'].includes(p.action)&&!p.order&&!p.workId?btn('savePlan','Save draft / repeat','CalendarDays','outline'):''}${btn('commit',label,'Check','primary')}</footer></div>`)
 dialog.scrollTop=0
 $('#confirm button').focus()
}
async function run(fn,clear=true){
 if(S.busy)return
 S.busy=true
 if(clear)all('.error').forEach(x=>x.hidden=true)
 try{await fn()}catch(e){error(e)
  if(e.message.includes('period changed since review')){
   const f=$('dialog form'),a=f?.dataset.action
   if(f&&['yearclose','lock'].includes(a)){
    const day=$('[name=day]',f).value
    modal('Review changed',full(note(e.message))+'<footer>'+btn('refreshClose','Refresh and review','','primary',a+'|'+day)+'</footer>')
   }
  }
 }finally{S.busy=false}
}
document.addEventListener('click',e=>{
 const el=e.target.closest('[data-act]')
 if(el)run(()=>action(el.dataset.act,el.dataset.val,el))
})
document.addEventListener('submit',e=>{e.preventDefault();run(()=>submit(e.target))})
document.addEventListener('input',e=>{
 const t=e.target
 if(t.id==='query'){const pos=t.selectionStart;S.query=t.value;render();const target=$('#query');target.focus();target.setSelectionRange(pos,pos)}
 if(t.closest('#items')||t.name==='currency')updateTotal()
 if(t.id==='global')searchRecords(t.value)
 if(t.closest('.jline'))updateDifference()
})
document.addEventListener('toggle',e=>{
 if(e.target.matches('.deskGroup')&&e.target.open)S.desk=e.target.dataset.group
},true)
document.addEventListener('change',e=>run(async()=>{
 const t=e.target,v=t.value
 if(t.closest('[data-action="payRun"]')){
  if(t.closest('.readyPay fieldset'))t.form.dataset.adjusted='1'
  refreshPay()
 }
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
 if(t.id==='sampleEntry')changeExample(v)
 if(t.id==='report')report(v)
 if(t.id==='ledgerFilter'){S.account=v;render()}
 if(t.id==='chequeBank'){S.chequeBank=v;render()}
 if(t.id==='bank'){S.bank=v;S.bankRecovery=false;render()}
 if(t.id==='locale'){S.locale=v;sessionStorage.setItem('alder-locale',v);render()}
 if(t.id==='csvFile'&&t.files[0]){
  if(t.files[0].size>500000)throw new Error('Limit this import to 500 KB.')
  $('[name=csv]').value=await t.files[0].text()
 }
},false))
document.addEventListener('keydown',e=>{
 findKeys(e)
 if(e.key==='F1'&&S.session?.user){
  e.preventDefault()
  if(dialog.open){explainForm();return}
  if(S.data&&!explainForm())go('Help')
  return
 }
 if(dialog.open||!S.data)return
 if(e.key==='/'&&!e.target.closest('input,select,textarea')){e.preventDefault();run(()=>action('search'))}
 if(e.ctrlKey&&e.key.toLowerCase()==='k'){e.preventDefault();run(()=>action('search'))}
 if(e.altKey&&e.key.toLowerCase()==='j'&&can()){e.preventDefault();run(()=>openForm('journal'))}
 if($('.layout.open')){
  if(e.key==='Escape'){e.preventDefault();toggleMenu(false)}
  if(e.key==='Tab'){
   const buttons=all('#navigation button:not(:disabled)').filter(x=>x.getClientRects().length)
   const edge=e.shiftKey?buttons[0]:buttons.at(-1)
   if(document.activeElement===edge){e.preventDefault();(e.shiftKey?buttons.at(-1):buttons[0])?.focus()}
  }
 }
})
document.addEventListener('invalid',e=>{for(let el=e.target.parentElement;el;el=el.parentElement)if(el.tagName==='DETAILS')el.open=true},true)
dialog.addEventListener('cancel',e=>{if(protect()){e.preventDefault();return}S.preview=null;clearDraft();clearFind()})
pickRange('six')
reload().catch(e=>{$('#app').innerHTML=`<main><h1>Cannot load Alder</h1>${note(e.message)}</main>`})
