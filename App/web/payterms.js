import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

function schedule(p){
 const changes=[eventBy(p.id),...evt('Employment change').filter(e=>e.parent==p.id)].sort((a,b)=>a.id-b.id)
 let list=new Map(),opening=true
 for(const e of changes){
  const t=e.data
  if(!('effectiveFrom' in t)){list.clear();opening=true}
  if(t.effectiveFrom==='')continue
  list.set(opening?p.hire:t.effectiveFrom,{...t,legacy:!t.effectiveFrom})
  opening=false
 }
 return [...list].sort(([a],[b])=>a.localeCompare(b))
}
export function rateTable(p){
 const s=schedule(p)
 return '<h3>Pay rate history</h3>'+table(['Effective','Basis','Frequency','#Rate','#Overtime'],s.map(([day,t])=>[day+(day>iso()?' · Scheduled':''),t.basis,t.cycle,cash(t.rate),cash(t.otRate)]))+
 (s[0][1].legacy?note('Earlier versions had no pay change dates. The last undated terms are the opening rate for unpaid work. Verify those terms before posting.'):'')
}
export function payDateInput(id){
 if(!id)return ''
 return full(input('effectiveFrom','New pay terms effective from','','date','data-opt')+
 '<p class="caption">Enter a date only for a new rate, overtime rate, basis or frequency. Hourly pay follows the dates worked. Posted pay stays unchanged.</p>')
}
function normal(a,b,cycle){
 const n=(Date.parse(b)-Date.parse(a))/86400000+1
 if(cycle==='Weekly'||cycle==='Biweekly')return n===(cycle==='Weekly'?7:14)
 if(a.slice(0,7)!==b.slice(0,7))return false
 const last=new Date(Date.parse(b)+86400000).getUTCDate()===1
 if(cycle==='Monthly')return a.endsWith('01')&&last
 return a.endsWith('01')&&b.endsWith('15')||a.endsWith('16')&&last
}
export function periodReview(){
 return `<div class="full salaryReview" hidden><div data-reason></div>${select('periodChoice','How should this period be paid?',[['','Choose after review'],['full','Confirm full instalment'],['adjust','Use a reviewed adjustment']])}</div>`
}
export function payReview(row,p,a,b){
 const field=$('.salaryReview',row),option=$('[name=periodChoice]',field)
 const terms=schedule(p),start=terms.filter(([k])=>k<=a).at(-1)?.[1]||terms[0][1]
 const later=terms.filter(([k])=>k>a&&k<=b)
 const isSalary=start.basis==='Salary'
 const changed=later.some(([,t])=>t.rate!==start.rate)
 const odd=isSalary&&a&&b&&(changed||!normal(a,b,start.cycle))
 const automatic=$('[name=calc]',row)?.value==='cra'
 $('[data-basis]',row).textContent=start.cycle+' · '+cash(start.rate)+(isSalary?' / year':' / hour')+(later.length?' · Pay changes during this period':'')
 field.hidden=!odd
 option.disabled=!odd||automatic
 option.closest('label').hidden=automatic
 option.querySelector('[value=full]').disabled=changed
 const key=[a,b,automatic].join('|')
 if(option.dataset.period!==key)option.value=''
 option.dataset.period=key
 $('[name=note]',row).required=!!odd&&!automatic
 if(odd)$('[data-reason]',field).innerHTML=note((changed?'Salary changes during this period. ':'Dates differ from a full '+start.cycle.toLowerCase()+' cycle. ')+(automatic?'Choose a verified manual register. Automatic deductions are unavailable for this period.':(changed?'Adjust the opening salary amount or split the period. ':'Check full pay or enter a signed adjustment. ')+'Explain the decision below.'))
}
export function breakdown(d){
 if(!d.payTerms)return ''
 let msg=d.periodChoice?note((d.periodChoice==='full'?'Full instalment approved':'Adjusted instalment')+' · '+d.note):''
 if(d.basis==='Salary'&&d.payTerms.length>1)msg+=table(['From','#Annual salary'],d.payTerms.map(t=>[t.fromDay,cash(t.rate)]))
 if(d.basis==='Hourly'&&d.rateSegments?.length)msg+=table(['Rate from','Hours','#Rate','#Base','OT hours','#OT rate','#OT pay','#Leave pay'],d.rateSegments.map(x=>[x.fromDay,minor(x.regular),cash(x.rate),cash(x.base),minor(x.overtime),cash(x.otRate),cash(x.otPay),cash(x.leavePay)]))
 return msg
}

