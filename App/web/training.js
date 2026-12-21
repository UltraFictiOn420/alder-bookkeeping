import {$,all,S,h,icon,btn,badge,minor,cash,iso,date,evt,eventBy,form,full,hidden,note} from './ui.js'

const action=(a,label,v='',style='outline small',ic='')=>btn(a,label,ic,style,v)
const totals=(list,k)=>list.reduce((sum,x)=>sum+BigInt(x[k]),0n)
const hour=x=>minor(x).replace(/\.00$/,'')
const range=p=>date(p.start)+' – '+date(p.end,true)
const pending=p=>S.data.timeRows.find(t=>t.status==='Pending'&&t.day>=(p.nextDay||p.start)&&t.day<=(p.nextEnd||p.end))
const sample=()=>S.data.book.practice&&S.data.staffAccess
const fresh=()=>action('freshPractice','Open a stocked copy','','primary','Plus')
export function trainingBanner(location='overview'){
 if(!sample())return ''
 const d=S.data,p=d.payday,center=location==='practice',home=location==='overview'
 const tools=home?action('go','Practice centre','Practice'):''
 if(!p)return `<section class="trainIntro abnotice"><div><b>This is an earlier practice book</b><p>Start the same business with complete sample pay, sales and bank records. Your existing work stays in this copy.</p></div><div class="row">${fresh()}</div></section>`
 const exercise=d.exercise
 let next,title,detail
 if(p.problem){
  title='Review the next payroll'
  detail=p.problem
  next=pending(p)?action('timeDecision','Review hours',pending(p).id,'primary'):action('customRun','Custom payroll','','primary')
 }else if(p.staff.length){
  title='Payday is ready'
  detail=range(p)+'  ·  '+p.staff.length+' '+(p.staff.length===1?'employee':'employees')+'  ·  '+cash(p.summary.gross)+' gross'
  next=action('payRun','Run payroll','','primary','HandCoins')
 }else{
  const t=pending(p)
  title='Team paid through '+date(p.end,true)
  detail=t?'One timesheet needs your decision before the next run.':'Prepare the next period to add fictional shifts. You review the pay before it posts.'
  next=t?action('timeDecision','Review next shift',t.id,'primary'):action('nextPeriod','Prepare next payday','','primary','CalendarDays')
 }
 if(p.unpaid?.length){
  title=p.remaining?'Finish the split payroll':'Payroll still in progress'
  const missing=p.unpaid.map(x=>{
   const member=d.staff.find(t=>t.id===x.id)
   const name=member?[member.first,member.last].filter(Boolean).join(' '):x.code
   return name+' · '+date(x.start,true)+' – '+date(x.end,true)+' · '+(x.salary?'salary days outstanding':x.shifts+' shifts · '+minor(x.hours)+' hours')
  })
  detail+=(p.remaining?' · Check remaining deductions manually. ':' · Finish the prepared roster, then review the remaining dates. ')+missing.join(' / ')
 }
 const eyebrow=(home?d.book.name+'  /  '+d.book.config.locality+' · '+d.book.region:'Fictional payroll')+(exercise?'  /  '+exercise.checks.filter(Boolean).length+' of 5 month-end checks':'')
 return `<section class="trainIntro abnotice"><div><span class="trainLabel">${h(eyebrow)}</span><h2>${h(title)}</h2><p>${h(detail)}</p></div>
  <div class="row">${next}${tools}${center?action('section','Pay stubs','Payroll/Pay stubs'):''}${location==='payroll'?action('customRun','Custom run'):''}</div></section>`
}
export function nextPeriod(){
 const p=S.data.payday
 if(!sample()||!p?.nextDay)throw Error('Open a practice company and complete the current pay period first.')
 form('practiceNext','Prepare the next payday',hidden('id',p.id)+full(`<h3>${date(p.nextDay,true)} – ${date(p.nextEnd,true)}</h3>
 <p>Add a new set of fictional shifts for the original team. Existing hours and decisions stay in place. New shifts are pre-approved for training. No wages or bank entries will post yet.</p>
 <label class="check"><input name="confirm" type="checkbox" value="yes" required>Add these sample shifts to ${h(S.data.book.name)}</label>`),'Prepare shifts')
}
export function payHeader(p){
 const automatic=p.staff.some(s=>s.calc==='cra')
 return full(`<div class="trainingPay"><span class="trainLabel">Practice register  /  ${h(S.data.book.currency)}</span>
 <div class="spread"><h3>${range(p)}</h3><b>Pay on ${date(p.day,true)}</b></div>
 <div class="payTotal" aria-live="polite"></div>
 <p>${p.remaining?'Split period. Enter the verified remaining deductions and check leave before posting.':automatic?'Using the employee elections and Canadian tables in this copy.':'Deductions and contributions come from a fictional sample register.'} Review each person below. You can adjust the run before posting.</p></div>`)+
 hidden('start',p.start)+hidden('end',p.end)+hidden('day',p.day)
}
export function payMember(x,body,checked){
 const r=S.data.payday.details.find(y=>y.staff===x.id)
 const breakdown=k=>Object.entries(r[k]).filter(([,v])=>v).map(([n,v])=>h(n)+' '+cash(v)).join(' · ')
 return `<section class="payrow readyPay" data-person="${x.id}"><div class="payLine">
 <label class="check"><input type="checkbox" ${checked?'checked':''}><span><b>${h(r.name)}</b><small>${h(x.code)} · ${h(x.job)}</small></span></label>
 <div class="payValue"><span>Gross <b>${cash(r.gross)}</b></span><span>Net <b>${cash(r.net)}</b></span></div></div>
 <p class="caption" data-earned></p>
 <details><summary>Review pay &amp; deductions</summary>
 <div class="payterms"><b data-basis></b> · ${h(r.method)}<br>${h(x.benefitPlan)} · ${cash(r.withheld)} withheld · ${cash(r.extra)} employer
 <div class="payBreakdown"><div><b>Employee deductions</b> ${breakdown('employee')}</div><div><b>Employer contributions</b> ${breakdown('employer')}</div></div></div>
 ${body}</details></section>`
}
export function payTotals(el){
 const box=$('.payTotal',el)
 if(!box)return
 const selected=all('.readyPay',el).filter(e=>$('input[type=checkbox]',e).checked)
 const list=selected.map(e=>S.data.payday.details.find(x=>x.staff==e.dataset.person))
 box.innerHTML='<div><small>People</small><strong>'+list.length+'</strong></div>'+[['gross','Gross pay'],['withheld','Deductions'],['net','Take-home pay']].map(([k,h])=>`<div><small>${h}</small><strong>${cash(totals(list,k))}</strong></div>`).join('')
 if(el.dataset.adjusted)box.innerHTML='<p>Amounts edited. Review payroll to see the recalculated totals.</p>'
}
export function practiceDesk(){
 if(!sample())return ''
 const p=S.data.payday,e=S.data.exercise
 if(!p||!e)return trainingBanner('practice')
 const n=k=>evt(k).length
 const stat=[['Employees',n('Employee'),'Employees'],['Customers',n('Customer'),'Contacts'],['Suppliers',n('Supplier'),'Contacts'],
  ['Invoices',n('Invoice'),'Sales'],['Bills',n('Bill'),'Purchases'],['Pay stubs',n('Pay detail'),'Payroll/Pay stubs']]
 const guide=`<div class="practiceStats">${stat.map(([k,q,v])=>`<button data-act="${v.includes('/')?'section':'go'}" data-val="${v}"><strong>${q}</strong><span>${k}</span></button>`).join('')}</div>`
 const prefix=e.tag.split('-')[0],doc=(k,ref)=>evt(k).find(x=>x.ref===prefix+'-'+ref)
 const invoice=doc('Invoice','OPEN2'),bill=doc('Bill','DUE2')
 const closed=x=>evt('Order closed').some(y=>y.parent===x.id)
 const paid=x=>evt('Payment').filter(y=>y.parent===x.id).reduce((s,v)=>s+v.data.original,0)>=x.data.gross||evt('Credit').some(y=>y.parent===x.id)
 const trade=(t,x,cmd)=>x?[t,x.data.name+' · '+x.ref+' · '+cash(x.data.gross)+' originally. Inspect the open balance and apply the remaining amount once.',paid(x)?'View document':cmd,paid(x)?'document':'practiceSettle',x.id,paid(x)]:null
 const order=(t,ref)=>{let x=doc('Order',ref);return x?[t,x.ref+' · '+x.data.name+' · '+cash(x.data.net)+' before tax. Check the agreed items before converting.',closed(x)?'View order':'Open order','orderView',x.id,closed(x)]:null}
 const draft=S.data.unfinished.find(x=>x.fields.ref===prefix+'-DRAFT1')
 const wage=evt('Pay detail').filter(x=>!S.data.cancelled.includes(x.id)).at(-1)
 const t=S.data.timeRows.find(x=>x.status==='Pending')
 const groups=[
 ['People & pay','UsersRound',[
  [p.staff.length?'Run the team payroll':'Check the latest register',p.staff.length?'The prepared hours include regular time, overtime and leave in the first cycle. Check the totals and open the preview.':'Open the posted batch to inspect each person’s statement.',p.staff.length?'Run payroll':'View batch',p.staff.length?'payRun':'batch',p.staff.length?'':wage?.data.batch,!p.staff.length],
  t?['Review the next shift',S.data.staff.find(x=>x.id===t.staff)?.first+' · '+date(t.day,true)+' · '+hour(t.regular)+' regular hours and '+hour(t.overtime)+' overtime. Decide which hours to approve.','Review time','timeDecision',t.id]:['Review attendance','Compare paid and approved hours. Find the next open shift.','See time','section','Payroll/Time approval',true],
  ['Read a pay stub','Trace gross to net and compare the year-to-date column with employee earnings.','Latest stub','stub',wage?.id],
  ['Check leave banks','Compare vacation used with the amount earned on each run.','View balances','section','Employees/Leave balances'],
  ['Review payroll liabilities','Compare the recorded remittances with the balance still owing in account 2200.','Remittances','section','Payroll/Remittances'],
  ['Look up an employment offer','Compare an original offer letter with the current pay terms.','Personnel files','section','Employees/Personnel files']]],
 ['Sales & purchases','ReceiptText',[
  trade('Receive a customer payment',invoice,'Receive payment'),trade('Pay a supplier',bill,'Pay bill'),
  order('Turn a quote into an invoice','ORD201'),order('Fill a sales order','ORD202'),order('Convert a purchase order','ORD203'),
  draft?['Finish a saved invoice',draft.fields.ref+' · Check the amount and source before posting.','Resume draft','resumeWork',draft.workId]:['Inspect the sales ledger','Find the invoice you worked on. Confirm its balance.','View sales','go','Sales',!!doc('Invoice','DRAFT1')],
  ['Match the paperwork','Download an original receipt and follow its journal back to the purchase.','Documents','go','Documents']]],
 ['Banking & operations','Landmark',[
  ['Reconcile a month','Find the copied expense, transfer and fee using the five checks below.','Month-end','workshop','steps',e.passed],
  ['Prepare a practice cheque','Inspect the numbered supplier expense, or number the new payroll cheque after a run. Use plain paper.','Cheques','go','Cheques'],
  ['Review monthly postings','Check the lease and recurring contract. Post the right occurrence or record a skip.','Schedules','section','Accounting/Drafts & recurring'],
  ['Count stock','Compare receipts, issues and carrying values for three different stock items.','Inventory','report','Inventory valuation'],
  ['Check equipment costs','Trace each purchase to its six monthly charges.','Fixed assets','report','Fixed asset register'],
  ['Review financing and budgets','Compare principal with interest and check spending against the budget.','Operations','go','Operations'],
  ['Inspect sales tax','Review the fictional 5% exercise and trace it to the invoices and purchases.','Tax centre','go','Tax centre'],
  ['Review outstanding work','Investigate the open tasks and see the evidence behind each journal.','Review','go','Review']]]
 ]
 return trainingBanner('practice')+guide+`<section class="exerciseDesk"><div class="spread"><h2>Practise a task</h2><span data-task-count>${groups.reduce((count,[,,items])=>count+items.filter(Boolean).length,0)} tasks</span>${action('workshop','Go to lessons','lessons')}</div>
 <p>Select a task to work directly in the sample books. Changes stay in this practice copy.</p>${entryLab()}
 ${groups.map(([title,ic,items])=>`<details class="deskGroup" data-group="${h(title)}" ${S.desk===title||!S.desk&&title===groups[0][0]?'open':''}><summary>${icon(ic)} ${h(title)} <small>${items.filter(Boolean).length} tasks</small></summary>
 ${items.filter(Boolean).map(([title,info,label,act,value,done])=>`<div class="deskItem"><div><b>${h(title)}</b> ${done?badge('Done','green'):''}<p>${h(info)}</p></div>${action(act,label,value)}</div>`).join('')}</details>`).join('')}</section>`
}


export const samples=[
 ['Invoice','Customer invoice','Bill one of your repeat customers for completed work.'],
 ['Bill','Supplier bill','Record the new delivery with a supplier reference and terms.'],
 ['Expense','Paid expense','File a small courier charge paid with the company card.'],
 ['remit','Payroll remittance','Review the outstanding payroll liability before clearing the account.'],
 ['taxpayment','Training tax payment','Apply any eligible input credits to the fictional training balance.'],
 ['receive','Receive inventory','Restock the main supply item. Compare the new average cost.'],
 ['consume','Issue inventory','Use two units for a customer job and check cost of goods sold.'],
 ['repay','Loan instalment','Separate this instalment into principal and interest.'],
 ['depreciate','Equipment depreciation','Post the next month on the original equipment schedule.'],
 ['budget','Budget target','Add a monthly travel allowance to the operating plan.'],
 ['transfer','Petty cash transfer','Top up the cash float from chequing.'],
 ['journal','Journal entry','Record a bank charge in the practice month.'],
 ['import','Bank CSV','Review an example import for the corporate card.'],
 ['journalPreview','Journal CSV','Verify a balanced two-line journal before posting.']
]
function entryLab(){
 return `<div class="entryLab"><div><label for="sampleEntry" class="trainLabel">Try a prepared entry</label>
 <select id="sampleEntry">${samples.map(([key,title])=>`<option value="${key}">${h(title)}</option>`).join('')}</select></div>
 <p id="entryHint">${h(samples[0][2])}</p>${action('exampleEntry','Open example','','outline small','FileText')}</div>`
}
export function changeExample(key){
 $('#entryHint').textContent=samples.find(x=>x[0]===key)[2]
}
export async function exampleEntry(key,openForm,issue,commerceAction,updateDifference){
 if(!sample()||!S.data.payday||!samples.some(x=>x[0]===key))throw Error('Choose a current practice copy first.')
 const D=S.data,p=D.payday,e=D.exercise,prefix=e.tag.split('-')[0],currency=D.book.currency
 const when=p.end,tag=prefix+' training',n=D.events.length+1,ref=prefix+'-TRY-'+n
 const set=(k,v)=>{const input=$('dialog [name="'+k+'"]');if(input)input.value=v}
 const intro=msg=>$('dialog form .fields').insertAdjacentHTML('afterbegin',full(note('Practice example · '+msg)))
 const examples=samples.find(x=>x[0]===key)
 const op=['remit','receive','consume','repay','depreciate','budget'].includes(key)
 const taxable=evt('Rule').find(x=>x.data.version==='DEMO')
 let message=examples[2]
 if(['Invoice','Bill','Expense'].includes(key)){
  issue(key)
  const parties=evt(key==='Invoice'?'Customer':'Supplier')
  const account=key==='Invoice'?evt('Invoice')[0].data.code:key==='Expense'?'5400':'5100'
  set('contact',parties[key==='Expense'?6:0].id);set('day',when)
  $('dialog [name=day]').dispatchEvent(new Event('input',{bubbles:true}))
  const d=new Date(when+'T12:00:00')
  d.setDate(d.getDate()+(key==='Invoice'?15:30))
  set('due',iso(d));set('code',account);set('bank','2150')
  set('amount',({Invoice:'850.00',Bill:'342.00',Expense:'28.75'})[key])
  set('memo',key==='Invoice'?S.session.training[e.sector].work.split('|')[0]:key==='Bill'?'Shop and office supplies':'Rush courier')
  set('tax',taxable?.id||'Outside scope')
  set('evidence','Training work order '+ref)
 }else{
  if(key==='transfer')commerceAction('transfer')
  else await openForm(op?'op':key,op?key:'')
  set('day',when);set('bank','1000');set('name',examples[1]);set('memo',examples[1])
  if(key==='remit'||key==='taxpayment'){
   const payroll=key==='remit'
   const owed=Math.max(0,-D.balances[payroll?'2200':'2100'])
   const credit=!payroll&&currency==='CAD'?Math.min(owed,Math.max(0,D.balances['1300'])):0
   if(owed<=credit){
    $('dialog').close();throw Error('This practice balance is already clear. Try a new payroll or sale first.')
   }
   set('amount',minor(owed-credit));set('recovery',minor(credit))
   const latest=D.lines.filter(l=>l.code===(payroll?'2200':'2100')||!payroll&&l.code==='1300').reduce((a,b)=>b.day>a?b.day:a,when)
   set('day',latest)
  }else if(key==='receive'||key==='consume'){
   const item=evt('Stock').find(x=>x.data.sku===prefix+'-KIT')
   set('name',item.data.name);set('sku',item.data.sku);set('units',key==='receive'?'5':'2')
   set('amount',minor(Math.round(item.data.value*5/item.data.units)))
  }else if(key==='repay'){
   set('id',evt('Loan')[0].id);set('amount','320.00');set('interest','54.00')
  }else if(key==='depreciate'){
   const asset=evt('Asset').find(a=>a.ref===prefix+'-A01')
   const i=evt('Depreciation').filter(a=>a.parent===asset.id).length
   const next=new Date(asset.day+'T12:00:00');next.setMonth(next.getMonth()+i+1,0)
   set('id',asset.id);set('name',asset.data.name);set('day',iso(next))
   message='Review the charge for '+asset.data.name+' through '+date(iso(next),true)+'.'
  }else if(key==='budget'){
   set('name','Operating plan');set('code','5400');set('amount','645.00');set('day',when.slice(0,8)+'01')
  }else if(key==='transfer'){
   set('fromBank','1000');set('toBank','1010');set('amount','100.00');set('fee','0.00')
  }else if(key==='journal'){
   const rows=all('dialog .jline')
   $('[data-code]',rows[0]).value='5800';$('[data-code]',rows[1]).value='1000'
   $('[data-debit]',rows[0]).value='18.50';$('[data-credit]',rows[1]).value='18.50'
   set('memo','Account service charge · '+ref)
   updateDifference()
  }else if(key==='journalPreview'){
   set('csv',`reference,date,kind,description,account,debit,credit,dimension\n${ref},${when},Journal,Office delivery,5400,23.50,,Dispatch\n${ref},${when},Journal,Office delivery,1010,,23.50,Dispatch`)
  }else if(key==='import'){
   // The same references and amounts recur on a retry to exercise import duplicate detection.
   set('bank','2150')
   const rows=evt('Expense').filter(x=>x.ref===prefix+'-POS1')
   const pay=evt('Transfer').find(x=>x.ref===prefix+'-CARD')
   set('csv','date,description,amount,reference\n'+rows.map(x=>[x.day,x.data.memo,minor(-x.data.carrying),x.ref].join(',')).join('\n')+'\n'+[pay.day,'Card payment',minor(pay.data.amount),pay.ref].join(','))
   message='Match the card purchase and payment. The closing card balance is '+cash(pay.data.amount-rows[0].data.carrying)+'.'
  }
 }
 set('ref',ref)
 if(key!=='budget')set('tag',tag)
 intro(message)
}

