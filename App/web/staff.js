import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'
import {advanceButton,timeAction,leaveBreakdown} from './guard.js'
import {rateTable,payDateInput,periodReview,payReview,breakdown} from './payterms.js'
import {payHeader,payMember,payTotals,trainingBanner} from './training.js'
import {taxRow,calcChoice,toggleRow,receipt,taxFile} from './cra.js'

const name=p=>p.first+' '+p.last
const who=id=>S.data.staff.find(p=>p.id==id)
const link=p=>btn('profile',name(p),'','link',p.id)
const add=(a,t,v='')=>btn(a,t,'Plus','primary',v)
const action=(a,t,v='')=>btn(a,t,'','outline small',v)
const rpt=t=>action('report',t,t)
const fmt=s=>s?date(s,true):'—'
const pairs=items=>'<dl class="pairgrid">'+items.filter(([,v])=>v!==undefined&&v!==null&&v!=='').map(([k,v])=>`<div><dt>${h(k)}</dt><dd>${h(v)}</dd></div>`).join('')+'</dl>'
const work=['regular','overtime','vacation','sick']
const totalHours=x=>minor(work.reduce((s,k)=>s+BigInt(x[k]),0n))
const employeeOptions=()=>S.data.staff.map(p=>[p.id,p.code+' · '+name(p)])
const tags=()=>input('tag','Project or department','','text','data-opt maxlength="60"')
const dayAgo=days=>{let d=new Date();d.setDate(d.getDate()-days);return iso(d)}
const mine=(k,id)=>evt(k).filter(x=>x.parent==id).reverse()
const choice=(k,l,items,x)=>select(k,l,items,x)
const status=x=>badge(x,['Active','Approved','Paid'].includes(x)?'green':['On leave','Pending'].includes(x)?'gold':'')
const voided=e=>S.data.cancelled.includes(e.id)
function timeGrid(times){
 return table(['Work date','Employee','Project','#Regular','#OT','#Vacation','#Sick','Status',''],times.slice().sort((a,b)=>b.day.localeCompare(a.day)).map(t=>[btn('record',fmt(t.day),'','link',t.id),link(who(t.staff)),h(t.tag),...work.map(k=>minor(t[k])),status(t.status)+(t.correction?`<small><br>Corrected ${h(t.correctedOn)} · ${h(t.correctionReason)}</small>`:``),timeAction(t)]),'No time here yet. Record hours for a work date, then review them before payroll.')
}
function payGrid(list){
 return table(['Pay date','Employee','Period','#Gross','#Deductions','#Net',''],list.map(e=>{
  const d=e.data
  return [fmt(e.day),link(who(d.staff)),date(d.start)+' – '+date(d.end,true),cash(d.gross),cash(d.withheld),cash(d.net),btn('stub',voided(e)?'Reversed':'Pay stub','','link',e.id)]
 }),'Employee statements will appear after you post a pay run.')
}
function leaveGrid(people){
 return '<p class="caption">Hours through '+date(S.end,true)+'. Later changes are listed separately.</p>'+table(['Employee','Accrual per run in hours','#Vacation available','#Sick available','#Later vacation','#Later sick',''],people.map(p=>[link(p),minor(p.vacationCredit)+' vacation · '+minor(p.sickCredit)+' sick',minor(p.vacationBalance),minor(p.sickBalance),minor(p.vacationLedger.scheduled),minor(p.sickLedger.scheduled),action('leave','Adjust hours',p.id)]))
}
export function staffPage(){
 const payroll=S.page==='Payroll',D=S.data
 if(!D.staffAccess)return heading(S.page,'Restricted employee information')+note('Ask the owner to grant payroll access to your bookkeeping or review account in Settings. Company totals remain visible in the general ledger.')
 const people=D.staff, runs=evt('Payroll').reverse(),pending=D.timeRows.filter(x=>x.status==='Pending')
 const tabsList=payroll?['Pay runs','Pay stubs','Time approval','Remittances']:['Directory','Timesheets','Leave balances','Personnel files']
 const tab=tabsList.includes(S.tab)?S.tab:tabsList[0]
 const q=S.query.trim().toLowerCase(),found=people.filter(p=>[p.code,p.first,p.last,name(p),p.preferred,p.email,p.phone,p.department,p.job,p.manager,p.location,p.status,p.costCentre].join(' ').toLowerCase().includes(q))
 const top=heading(S.page,payroll?'From approved hours to individual statements · '+D.book.currency:'Employee files, time, leave and pay history',people.length?(payroll?action('go','Employees','Employees')+(D.payday?'':add('payRun','Run payroll')):action('go','Payroll','Payroll')+action('hours','Record time')+add('employee','Add employee')):add('employee','Add employee'))
 const controls=`<div class="spread">${tabs(tabsList,tab)}${btn('guide',payroll?'Payroll guide':'Employee guide','CircleHelp','link',payroll?'payRun':'employee')}</div>`
 const start=people.length?'':panel('Get started',`<div class="pad"><p>Add someone to the company, enter their pay terms and opening leave, then record and approve their time. Use fictional details in this evaluation edition.</p>${add('employee','Add your first employee')}</div>`)
 let body=''
 if(tab==='Directory'){
  const filtered=found.filter(p=>S.filter==='All'||p.status===S.filter)
  body=`<div class="strip">${[['Active employees',people.filter(p=>p.status==='Active').length],['On leave',people.filter(p=>p.status==='On leave').length],['Time to review',pending.length],['Approved, unpaid',D.timeRows.filter(t=>t.status==='Approved').length]].map(([s,n],i)=>`<button data-act="${i<2?'filter':'tab'}" data-val="${['Active','On leave','Timesheets','Timesheets'][i]}"><small>${s}</small><b>${n}</b></button>`).join('')}</div>`+
  panel('',`<div class="toolbar">${tabs(['All','Active','On leave','Inactive','Terminated'],S.filter,'filter')}<input id="query" type="search" aria-label="Filter employees" value="${h(S.query)}" placeholder="Name or department"></div>`+
  table(['Employee','Position','Department','Hired','Terms','Status',''],filtered.map(p=>[`<div class="who"><span class="initials">${h((p.first[0]+p.last[0]).toUpperCase())}</span><span>${link(p)}<small>${h(p.code+(p.preferred?' · '+p.preferred:''))}</small></span></div>`,h(p.job||'—'),h(p.department||'—'),fmt(p.hire),h(p.basis+' · '+p.cycle),status(p.status),action('profile','Open',p.id)]),'No matching employees. Change the status filter or clear the search.','directory'))
 }else if(tab==='Timesheets'||tab==='Time approval'){
  body=panel('Timesheets',`<div class="toolbar">${tabs(['All','Pending','Approved','Paid','Rejected'],S.filter,'filter')}${rpt('Timesheets')}</div>`+timeGrid(D.timeRows.filter(t=>S.filter==='All'||t.status===S.filter)),add('hours','Record time'))
 }else if(tab==='Leave balances')body=panel('Available hours',leaveGrid(people),rpt('Leave balances'))
 else if(tab==='Personnel files')body=panel('Restricted files',filesGrid(evt('Personnel file').reverse()),add('personnelFile','Attach file'))
 else if(tab==='Pay runs'){
  body=`<div class="row">${['Employee earnings','Employee year to date','Payroll register','Payroll components',...(S.data.reports['Canadian deductions']?['Canadian deductions']:[])].map(rpt).join('')}${btn('go','Cheques','Printer','outline','Cheques')}</div>`+
  (pending.length&&!D.payday?note(pending.length+' time record(s) waiting for review. Approve or reject them before including those dates in a run.'):'')+
  panel('Payroll history',table(['Pay date','Reference','Employees','#Gross','#Deductions','#Employer','#Net','Journal'],runs.map(e=>{
   const d=e.data
   return [fmt(e.day),btn('batch',e.ref,'','link',e.id),d.voidOf?'Reversal':d.count||'Group only',...[d.gross,d.withheld,d.extra,d.net].map(x=>cash(x)),lineLink(e.journal)]
  }),'No runs posted. Check pay terms, review time, then choose Run payroll.'),action('op','Group journal','payroll'))+
  note('Use Pay & tax in the employee file to set up eligible Canadian deductions. Use a verified manual register for other pay. Posting records net pay without moving money.')
 }else if(tab==='Pay stubs')body=panel('Individual pay statements',payGrid(evt('Pay detail').reverse()),rpt('Employee earnings'))
 else body=panel('Remittances',table(['Date','Reference','#Amount','Journal'],evt('Remittance').reverse().map(e=>[fmt(e.day),h(e.ref),cash(e.data.amount),lineLink(e.journal)]),'No remittances recorded.'),action('op','Record remittance','remit'))
 return top+(payroll||tab==='Directory'?trainingBanner(payroll?'payroll':'employees'):'')+controls+start+(!people.length&&!payroll?'':body)
}
function filesGrid(files){
 return table(['Employee','Date','Category','Download','Version'],files.map(e=>[link(who(e.parent)),fmt(e.day),h(e.data.category),btn('download',e.data.name,'Paperclip','link',e.id),e.data.version]),'Add a trusted, fictional PDF or image to an employee file.')
}
function profile(id,tab='Profile'){
 const p=who(id)
 if(!p)throw Error('Reopen the employee directory.')
 const ca=S.data.book.country==='CA'
 const tabsList=['Profile','Pay & tax','Time & leave','Pay stubs','Files & notes','Changes']
 let body=''
 if(tab==='Profile')body='<h3>Personal & contact</h3>'+pairs([['Legal name',[p.first,p.middle,p.last].filter(Boolean).join(' ')],['Preferred name',p.preferred],['Pronouns',p.pronouns],['Birth date',fmt(p.birth)],['Email',p.email||'—'],['Phone',p.phone||'—'],['Mobile',p.mobile],['Address',[p.unit,p.street,p.city,p.homeRegion,p.postal,p.homeCountry].filter(Boolean).join(', ')],['Emergency contact',p.emergencyName||'—'],['Relationship',p.relationship],['Emergency number',p.emergencyPhone]])+
 '<h3>Employment</h3>'+pairs([['Status',p.status],['Category',p.category],['Hired',fmt(p.hire)],['Last day',p.end&&fmt(p.end)],['Position',p.job||'—'],['Manager',p.manager],['Department',p.department],['Work location',p.location],['Employment region',p.region],['Local jurisdiction',p.locality],['Cost centre',p.costCentre],['Next review',p.reviewDate&&fmt(p.reviewDate)],['Notes',p.notes]])
 if(tab==='Pay & tax')body='<h3>Latest compensation on file</h3>'+pairs([[p.basis==='Salary'?'Annual salary':'Hourly rate',cash(p.rate)],['Overtime per hour',cash(p.otRate)],['Pay schedule',p.cycle],['Standard weekly hours',minor(p.standard)],['Payment method',p.method],['Bank ending',p.bankLast?'•••• '+p.bankLast:''],['Benefits plan',p.benefitPlan],['Provider reference',p.provider],['Tax classification',p.classification],['Filing status',p.filingStatus],['Tax locality',p.taxLocality],[ca?'SIN ending':'SSN ending',p.govLast?'••• '+p.govLast:'—'],[ca?'TD1 received':'W-4 received',fmt(p.federalForm)],[ca?'Regional form received':'State form received',fmt(p.regionalForm)]])+leaveGrid([p])
 if(tab==='Pay & tax')body+=rateTable(p)+taxFile(id)
 if(tab==='Time & leave')body=leaveGrid([p])+timeGrid(S.data.timeRows.filter(t=>t.staff==id))+table(['Date','Leave bank','#Adjustment','Reason',''],mine('Leave change',id).map(e=>[fmt(e.day),h(e.data.bank),minor(e.data.hours),h(e.data.note),advanceButton(e)]),'No manual leave adjustments.')
 if(tab==='Pay stubs')body=payGrid(mine('Pay detail',id))
 if(tab==='Files & notes')body=`<div class="row">${action('personnelFile','Attach file',id)+action('staffNote','Add note',id)}</div>`+filesGrid(mine('Personnel file',id))+table(['Date','Subject','Notes'],mine('Employee memo',id).map(e=>[fmt(e.day),h(e.data.topic),h(e.data.note)]),'No notes recorded.')
 if(tab==='Changes')body=table(['Date','Version','Position','Status','#Rate','Reason'],[...mine('Employment change',id),eventBy(id)].map(e=>[fmt(e.day),btn('record','#'+e.id,'','link',e.id),h(e.data.job),status(e.data.status),cash(e.data.rate),h(e.data.change||'New employee')]))
 modal(name(p)+' · '+p.code,`<div class="spread"><p>${h([p.job,p.department,p.region].filter(Boolean).join(' · '))}</p>${status(p.status)}</div><div class="tabs">${tabsList.map(t=>btn('personTab',t,'',t===tab?'on':'',id+'|'+t)).join('')}</div><div class="inside">${body}</div><footer>${action('employee','Edit profile',id)+action('hours','Record time',id)+action('payRun','Run payroll',id)+action('print','Print this tab')}</footer>`,true)
}
function editEmployee(id){
 const p=who(id)||{},b=S.data.book,ca=b.country==='CA'
 const field=(k,l,req=false,typ='text',extra='')=>input(k,l,p[k]??'',typ,(req?'':'data-opt ')+extra)
 const opt=(k,l)=>field(k,l)
 const dt=(k,l)=>field(k,l,false,'date')
 const four=(k,l)=>field(k,l,false,'text','inputmode="numeric" pattern="[0-9]{4}" maxlength="4" autocomplete="off"')
 const money=(k,l,req=false)=>amt(l,k,p[k]!=null?minor(p[k]):'',!req)
 const pick=(k,l,items)=>select(k,l,items,p[k])
 const section=(t,s='')=>full(`<h3 class="part">${t}</h3>${s?'<p class="caption">'+s+'</p>':''}`)
 const more=(t,fields)=>full(`<details class="folder"><summary>${t}</summary><div class="fields">${fields}</div></details>`)
 form('employee',id?'Edit employee · '+name(p):'Add employee',
 full(note('Use fictional information. Required fields have a star. Store full government and banking numbers outside Alder.'))+
 (id?hidden('id',id)+hidden('version',p.revision)+full(field('change','Reason for change *',true)):'')+
 section('Identity & job')+field('code','Employee number *',true,'text',id?'readonly':'placeholder="EMP-003" maxlength="25"')+pick('status','Status *',['Active','On leave','Inactive','Terminated'])+
 field('first','Legal first name *',true)+field('last','Legal last name *',true)+opt('job','Job title')+opt('department','Department')+
 input('hire','Hire date *',p.hire||iso(),'date')+dt('end','Last day of work')+select('region','Employment region *',S.session.regions[b.country],p.region||b.region)+pick('category','Employee type *',['Full-time','Part-time','Temporary','Seasonal','Casual'])+
 payDateInput(id)+section('Pay terms','Enter a full annual salary or the regular hourly rate in '+b.currency+'.')+
 pick('basis','Pay basis *',['Hourly','Salary'])+money('rate','Hourly rate or annual salary *',true)+pick('cycle','Pay frequency *',['Biweekly','Weekly','Twice monthly','Monthly'])+pick('method','Payment method *',[ca?'Cheque':'Check','Direct deposit','Cash','Other'])+money('otRate','Overtime rate per hour')+money('standard','Standard hours per week')+
 more('Contact, address & emergency',opt('middle','Middle name')+opt('preferred','Preferred name')+opt('pronouns','Pronouns')+dt('birth','Date of birth')+field('email','Email',false,'email')+opt('phone','Phone')+opt('mobile','Mobile')+opt('street','Street address')+opt('unit','Unit / suite')+opt('city','City')+opt('homeRegion','Province or state')+opt('postal','Postal / ZIP code')+opt('homeCountry','Country')+opt('emergencyName','Emergency contact')+opt('relationship','Relationship')+opt('emergencyPhone','Emergency phone'))+
 more('Workplace, benefits & review',opt('manager','Reports to')+opt('location','Work location')+opt('locality','Local jurisdiction')+opt('costCentre','Cost centre')+opt('benefitPlan','Benefits plan')+dt('reviewDate','Next review date')+full(opt('notes','Profile notes')))+
 more('Vacation & sick leave',full(note('Decimal hours. Adjacent split payments normally share the cycle allowance. Check each credit before posting. To correct existing balances, use Adjust hours.'))+(!id?money('openingVacation','Opening vacation hours')+money('openingSick','Opening sick hours'):'')+money('vacationCredit','Vacation earned per run')+money('sickCredit','Sick time earned per run'))+
 more('Payroll records & tax forms',four('govLast',(ca?'SIN':'SSN')+' · last 4 only')+four('bankLast','Bank account · last 4 only')+dt('federalForm',(ca?'TD1':'W-4')+' received')+dt('regionalForm',ca?'Regional form received':'State form received')+opt('filingStatus','Filing status')+opt('classification','Tax classification')+opt('provider','Payroll provider reference')+opt('taxLocality','Tax locality')),
 id?'Save new version':'Save employee',true)
}


function payRun(id,custom=false){
 const ready=S.data.payday
 if(S.data.book.practice&&!custom&&!ready){
  return modal('Choose your practice payroll',note('This practice copy predates prepared paydays. Create a stocked copy with five employees, six months of pay history and approved hours. The current book stays available.')+
    '<footer>'+action('customRun','Continue with my records',id)+add('freshPractice','Open a stocked copy')+'</footer>')
 }
 if(ready&&!custom&&!id&&!ready.summary){
  return modal('Practice payroll',trainingBanner('payroll')+note('For a period or roster of your own, select Custom run.'))
 }
 const prepared=!custom&&ready?.summary&&(!id||ready.staff.some(r=>r.id==id))?ready:null
 const list=S.data.staff.filter(p=>p.status!=='Inactive'&&(!id||p.id==id)&&(!prepared||prepared.staff.some(r=>r.id===p.id)))
 if(!list.length)return modal('No eligible employees',note('Add an employee or review the employment status before running payroll.')+add('employee','Add employee'))
 const side=k=>full('<h3>'+ (k==='employee'?'Employee deductions':'Employer contributions')+'</h3>')+S.data[k].map(x=>amt(x,k+'_'+x,'',true)).join('')
 const members=list.map(p=>{
  const fields=`<fieldset class="fields" ${id||prepared?'':'hidden disabled'}>
  ${taxRow(p)}${periodReview()}${amt('Bonus or other earnings','otherPay','',true)+amt('Signed adjustment','adjustment','',true)+input('note','Reason for irregular or extra pay','','text','data-opt maxlength="180"')+input('tag','Cost centre',p.costCentre,'text','data-opt maxlength="60"')}
  ${amt('Vacation accrued in hours','vacationCredit',minor(p.vacationCredit),true)+amt('Sick time accrued in hours','sickCredit',minor(p.sickCredit),true)}
  ${prepared?'':full(select('perRun','Split period leave policy',[['cycle','One credit per pay cycle'],['perRun','Credit again for this payment']],'cycle'))}
   ${side('employee')+side('employer')}</fieldset>`
  if(prepared)return payMember(p,fields,true)
  return `<section class="payrow" data-person="${p.id}">
   <label class="check"><input type="checkbox" ${id?'checked':''}><b>${h(name(p))} · ${h(p.code)}</b> <span data-basis></span></label>
   <p class="caption" data-earned></p>${fields}</section>`
 }).join('')
 const dates=prepared?payHeader(prepared):input('start','Period from',dayAgo(13),'date')+input('end','Period through',iso(),'date')+input('day','Pay date',iso(),'date')+full(note('Select up to 40 employees. Only approved time is paid. Salary covers a full pay cycle including paid leave. Add a signed adjustment for a partial period. Blank amounts count as zero.'))
 form('payRun',prepared?'Run payroll · Practice':'Run payroll',(prepared?dates:'')+input('ref','Unique run reference',prepared?.ref||'','text','maxlength="45" placeholder="PAY-001"')+select('bank','Pay from',bankList(),prepared?.bank||'')+(prepared?'':dates)+full(members)+full('<label class="check"><input type="checkbox" name="verified" required value="yes">I checked earnings and inputs. I will verify deductions, contributions and net pay in the preview before posting.</label>')+(prepared?'':full(note('Review each employee’s components and the journal. File, remit and pay separately.'))),'Review payroll',true)
 if(prepared){
  for(const row of all('dialog .readyPay')){
   const d=prepared.details.find(x=>x.staff==row.dataset.person)
   const entry=prepared.staff.find(x=>x.id==row.dataset.person)
   for(const key of ['vacationCredit','sickCredit'])if(entry[key]!=null)$('[name="'+key+'"]',row).value=entry[key]
    const calc=$('[name=calc]',row)
   if(calc)calc.value=entry.calc||'manual'
   for(const k of ['employee','employer']){
    for(const x of S.data[k])$('[name="'+k+'_'+x+'"]',row).value=minor(d[k][x]||0)
   }
   $('[name=note]',row).value=entry.note
  }
 }
 refreshPay()
}
export function refreshPay(){
 const el=$('form[data-action="payRun"]')
 if(!el)return
 const from=el.elements.start.value,to=el.elements.end.value
 for(const row of all('.payrow',el)){
  const p=who(row.dataset.person),field=$('fieldset',row)
  field.disabled=field.hidden=!$('input[type=checkbox]',row).checked
  toggleRow(row,p,el.elements.day.value)
  payReview(row,p,from,to)
  if(row.matches('.readyPay')){
   $('details',row).hidden=field.disabled
   if(field.disabled)$('details',row).open=false
  }
  const time=S.data.timeRows.filter(t=>t.staff===p.id&&t.day>=from&&t.day<=to)
  const approved=time.filter(t=>t.status==='Approved')
  const hours=k=>totals(approved,t=>t[k])
  const issue=time.some(t=>t.status==='Pending')?' · Pending time':time.some(t=>t.status==='Paid')?' · Already paid':''
  $('[data-earned]',row).textContent=minor(hours('regular'))+' regular · '+minor(hours('overtime'))+' overtime · '+minor(hours('vacation')+hours('sick'))+' paid leave'+issue
 }
 payTotals(el)
}
export function staffValues(el,p){
 const group=(row,k)=>Object.fromEntries(S.data[k].map(x=>[x,row[k+'_'+x]]))
 p.staff=all('.payrow',el).filter(row=>!$('fieldset',row).disabled).map(row=>{
  const person=who(row.dataset.person),fields=Object.fromEntries(all('fieldset input,[name=periodChoice]',row).filter(x=>!x.disabled).map(x=>[x.name,x.value.trim()]))
  return {...calcChoice(row),leavePolicy:$('[name=perRun]',row)?.value==='perRun'?'perRun':'cycle',id:person.id,version:person.revision,employee:group(fields,'employee'),employer:group(fields,'employer'),...Object.fromEntries(Object.entries(fields).filter(([k])=>!k.includes('_')))}
 })
 for(const k of Object.keys(p))if(!['start','end','day','ref','bank','verified','staff'].includes(k))delete p[k]
 if(!p.staff.length)throw Error('Select at least one employee for this run.')
}
export function payPreview(details,summary){
 if(!details)return ''
 return table(['Employee','#Base','#OT','#Leave','#Other / adj.','#Gross','#Deductions','#Employer','#Net'],[...details.map(d=>[h(d.name),...[d.base,d.otPay,d.leavePay,BigInt(d.otherPay)+BigInt(d.adjustment),d.gross,d.withheld,d.extra,d.net].map(x=>cash(x))]),['Total','','','','',...[summary.gross,summary.withheld,summary.extra,summary.net].map(x=>cash(x))]])+details.map(d=>`<details ${d.payTerms?.length>1||d.periodChoice?'open':''}><summary>${h(d.name)} · components</summary>${parts(d)}</details>`).join('')
}
function parts(d){
 const list=(key,label)=>Object.entries(d[key]).filter(([,n])=>Number(n)).map(([k,n])=>[label,h(k),cash(n)])
 return breakdown(d)+leaveBreakdown(d)+table(['Type','Component','#Amount'],[...list('employee','Employee'),...list('employer','Employer')],'No amounts entered for deductions or contributions.')+receipt(d)
}
function stub(id){
 const e=eventBy(id),d=e.data,run=eventBy(d.batch)
 const removed=new Set(evt('Pay cancellation').filter(x=>x.day<=e.day).map(x=>x.data.detail))
 const ytd=mine('Pay detail',d.staff).filter(x=>x.day<=e.day&&x.day.slice(0,4)===e.day.slice(0,4)&&!removed.has(x.id))
 const reversal=evt('Pay cancellation').find(x=>x.data.detail===e.id)
 modal('Pay statement · '+run.ref,`<div class="paper"><div class="spread"><h2>${h(S.data.book.name)}</h2>${badge(reversal?'REVERSED':S.data.book.currency,reversal?'red':'green')}</div>
 <h3>${h(d.name)} · ${h(d.code)}</h3><p>${fmt(d.start)} – ${fmt(d.end)} · ${h(d.department)} ${h(d.region)} · ${h(d.cycle)}</p>
 <div class="spread"><b>Paid ${fmt(e.day)} · ${h(d.method)}</b><h2>Net ${cash(d.net)}</h2></div>
 ${reversal?note('Reversed on '+fmt(reversal.day)+' · '+reversal.data.reason):''}
 ${table(['Earnings','Hours','#Basis','#Pay'],[[d.basis,minor(d.regular),d.rateSegments?.length>1&&d.basis==='Hourly'?'See rates below':cash(d.rate)+(d.basis==='Salary'?' / year':' / hr'),cash(d.base)],['Overtime',minor(d.overtime),d.rateSegments?.length>1?'See rates below':cash(d.otRate),cash(d.otPay)],['Vacation / sick',minor(d.vacation)+' / '+minor(d.sick),d.basis==='Salary'?'In salary':'Hourly',cash(d.leavePay)],['Other earnings','','',cash(d.otherPay)],['Adjustment','','',cash(d.adjustment)]])}
 ${d.note?note(d.note):''}${parts(d)}
 ${table(['Totals','#Gross','#Deductions','#Employer','#Net'],[['This statement',...['gross','withheld','extra','net'].map(k=>cash(d[k]))],['YTD through pay date',...['gross','withheld','extra','net'].map(k=>cash(totals(ytd,x=>x.data[k])))]])}
 <p>Leave accrued in hours · Vacation ${minor(d.vacationCredit)} · Sick ${minor(d.sickCredit)}</p><small>Employee runs only. Employer contributions are separate from take-home pay. Evaluation statement.</small></div>
 <footer>${lineLink(e.journal)}${action('profile','Employee file',d.staff)}${action('batch','Pay run',d.batch)}${['Cheque','Check'].includes(d.method)?action('go','Cheques','Cheques'):''}${btn('print','Print / PDF','Printer','primary')}</footer>`,true)
}
function batch(id){
 const e=eventBy(id),d=e.data,list=evt('Pay detail').filter(x=>x.data.batch==id)
 const voided=new Set(evt('Payroll').map(x=>x.data.voidOf))
 const last=!d.voidOf&&!voided.has(e.id)&&!evt('Payroll').some(x=>x.id>e.id&&!x.data.voidOf&&!voided.has(x.id))
 const why=evt('Remittance').some(x=>x.id>e.id||x.day>=e.day)?'Check later remittances first.':S.data.matches.some(m=>S.data.lines.some(l=>l.id===m.line&&l.journal===e.journal))?'Already reconciled. Review the bank statement first.':'' 
 modal('Payroll · '+e.ref,pairs([['Paid',fmt(e.day)],['Period',d.start?fmt(d.start)+' – '+fmt(d.end):'Group journal'],['Gross',cash(d.gross)],['Employee deductions',cash(d.withheld)],['Employer',cash(d.extra)],['Net',cash(d.net)]])+parts(d)+(d.voidOf?action('batch','Original pay run',d.voidOf):list.length?payGrid(list):'')+
 `<footer>${lineLink(e.journal)}${list.some(x=>['Cheque','Check'].includes(x.data.method))?action('go','Cheques','Cheques'):''}${senior()&&last?why?note(why):action('cancelRun','Reverse this run',id):''}${action('print','Print / PDF')}</footer>`,true)
}
export function staffAction(a,v){
 if(!['employee','profile','personTab','customRun','payRun','stub','batch','timeDecision','withdrawTime','hours','leave','staffNote','personnelFile','staffGrant','cancelRun'].includes(a))return false
 if(!S.data.staffAccess)throw Error('Employee access required.')
 const person=()=>select('id','Employee',employeeOptions(),v)
 switch(a){
  case 'employee':editEmployee(v);break
  case 'profile':profile(v);break
  case 'personTab':profile(...v.split('|'));break
  case 'customRun':payRun(v,true);break
  case 'payRun':payRun(v);break
  case 'stub':stub(v);break
  case 'batch':batch(v);break
  case 'hours':form(a,'Record time',person()+when()+full(note('Record one day at a time. Use decimal hours, for example 7.50 for seven hours and thirty minutes.'))+work.map(k=>amt(k[0].toUpperCase()+k.slice(1)+' hours',k,'',true)).join('')+tags()+input('note','Notes','','text','data-opt maxlength="220"'),'Submit for approval',true);break
  case 'withdrawTime':{
   const t=S.data.timeRows.find(t=>t.id==v)
   form(a,'Withdraw approved hours',hidden('id',v)+full(note(name(who(t.staff))+' · '+fmt(t.day)+' · '+totalHours(t)+' hours. This marks the old time as rejected. Enter and approve the corrected day separately.'))+full(input('note','Reason for correction')),'Withdraw hours');break}
  case 'timeDecision':{
   const t=S.data.timeRows.find(t=>t.id==v)
   form(a,'Review time',hidden('id',v)+full(note(name(who(t.staff))+' · '+fmt(t.day)+' · '+totalHours(t)+' hours'))+full(pairs([...work.map(k=>[k,minor(t[k])]),['Project',t.tag],['Notes',t.note]]))+select('decision','Decision',[['','Select decision'],'Approved','Rejected'])+input('note','Review note','','text','data-opt maxlength="220"'),'Save decision');break}
  case 'leave':form(a,'Adjust leave',person()+when()+select('bank','Leave bank',[['vacation','Vacation'],['sick','Sick']])+amt('Signed hours','hours')+full(input('note','Reason and evidence'))+full('<label class="check"><input type="checkbox" name="final" value="yes">Final settlement after the last day of work. Requires owner or reviewer approval.</label>'),'Adjust balance');break
  case 'staffNote':form(a,'Add a personnel note',person()+when()+full(input('topic','Subject'))+full('<label>Notes<textarea name="note" rows="5" maxlength="1200" required></textarea></label>'),'Add note');break
  case 'personnelFile':form(a,'Attach personnel file',person()+select('category','Category',['Employment','Benefits','Tax','Leave','Training','Review','Other'])+full('<label>PDF, JPEG or PNG · up to 4 MiB<input type="file" required id="evidence" accept=".pdf,.png,.jpg,.jpeg"></label>')+full(note('Use fictional files only. Anyone with employee access can see the file and its previous versions.')),'Attach file');break
  case 'staffGrant':{
   const m=S.data.members.find(x=>x.id==v)
   form(a,'Employee access',hidden('user',v)+hidden('enabled',m.staffAccess?'no':'yes')+full(note((m.staffAccess?'Remove':'Grant')+' access to profiles, personnel files, time, leave and payroll for '+m.name+' in this business. Changes take effect on the next request.')),'Confirm access change');break}
  case 'cancelRun':form(a,'Reverse employee payroll',hidden('id',v)+when()+input('ref','Reversal reference')+full(input('reason','Reason for reversal'))+full(note('Reopens included hours and reverses accrued and used leave. Handle any banking corrections separately.')),'Review reversal');break
 }
 return true
}
