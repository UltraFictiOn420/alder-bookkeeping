import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'
const link=(a,l,v)=>btn(a,l,'','outline small',v)
import {trainingBanner} from './training.js'
export function chooseCompany(preferred=''){
 const list=Object.fromEntries(Object.entries(S.session.training).filter(([,v])=>v.region==="AB"))
 const fresh=Object.keys(list)
 const other=Object.entries(S.session.scenarios).filter(([k])=>!list[k])
 form('practice','Choose a practice company',full(`<label>Fictional business<select name="scenario" id="practiceCompany">
 <optgroup label="Alberta · six months of books">${opts(fresh.map(k=>[k,list[k].city+' · '+list[k].name]))}</optgroup>
 <optgroup label="Other provinces and US states">${opts(other.map(([k,[n,co,r]])=>[k,n+' · '+r+' / '+co]))}</optgroup></select></label>`)+
 full('<div id="story"></div>')+full(note('All names and figures are fictional. Practice companies are separate from your other books. You can reset a scenario from Practice.')),'Start practice',true)
 const select=$('#practiceCompany')
 if(preferred&&S.session.training[preferred])select.value=preferred
 select.onchange=()=>{
  const v=S.session.training[select.value]
  $('#story').innerHTML=`<section class="abstory storyStart"><div class="abtop">${h(v.city)} · ${h(v.region)} &nbsp; / &nbsp; ${h(select.value)} &nbsp; / &nbsp; ${h(v.currency)}</div>
  <h2>${h(v.name)}</h2><p>${h(v.brief)}</p><div class="abfacts"><b>5 employees</b><b>10 customers</b><b>8 suppliers</b><b>12 pay runs</b></div>
  <p><strong>Your next payroll is ready.</strong> Join ${h(v.lead)} and the team. Post pay from approved shifts, follow a customer order, pay a bill or reconcile a bank statement.</p>
  <small>Six months of transactions, pay stubs, leave, tax examples, loans, inventory and source documents. All figures are fictional.</small></section>`
 }
 select.onchange()
}
export function classBanner(){
 return trainingBanner()
}
export function classroom(){
 const x=S.data.exercise
 if(!x)return ''
 const button=(t,k)=>link('exerciseStep',t,k)
 const q=x.challenge
 const steps=[
 ['Trace the copied expense',`Compare ${lineLink(x.source)} and ${lineLink(x.duplicate)}. Both record ${cash(x.duplicateAmount)} for ${h(x.tag)}-SHOP. Keep the supplier receipt, reverse only the journal copy and explain why.`,button('Correct the copy','copy')],
 ['Record the late transfer',`${h(x.payer)} transferred ${cash(x.receipt)} on ${date(x.end,true)}. Apply it to ${docLink(eventBy(x.invoice))}. Importing a statement never creates the receipt.`,button('Receive transfer','receive')],
 ['Enter the missing service charge',`The statement includes a ${cash(x.fee)} service fee. Enter it once on ${date(x.end,true)}. Debit 5800 and credit 1000.`,button('Start journal','fee')],
 ['Match the bank statement',`Use chequing 1000 through ${date(x.end,true)}. Confirm the proposed matches, including the transfer and fee. Enter the signed ending balance of ${cash(x.target)}.`,button('Open statement','bank')],
 ['Explain the ending balances',`At ${date(x.end,true)}, cash is ${cash(x.cash)} of ${cash(x.target)} expected. Receivables are ${cash(x.actualAR)} of ${cash(0)} expected. Payables are ${cash(x.actualAP)} of ${cash(x.ap)} expected. Leave the parts or supplies bill outstanding.`,button('Inspect balances','balances')]]
 return `<section class="abstory casework"><div class="abtop">${h(x.city)} &nbsp; / &nbsp; ${date(x.through,true)} – ${date(x.end,true)}</div>
 <div class="spread"><h2>${h(S.data.book.name)}</h2>${badge(x.passed?'Month complete':x.checks.filter(Boolean).length+' of 5 checks',x.passed?'green':'gold')}</div>
 <p>${h(x.brief)}</p><p>Meet ${h(x.lead)} and the team. Explore the rate change, new hire, leave and overtime across ${x.shifts} shifts. The pay examples are fictional. Some transactions include a training tax. The late transfer has no tax to add.</p>
 <div class="row">${btn('go','Meet the team','Users','outline small','Employees')}${button('Pay history','earnings')}${button('View six months','history')}</div></section>`+
 panel('Finish the month ending '+date(x.end,true),'<div class="absteps">'+steps.map(([title,explain,action],i)=>`<div><span class="abnum ${x.checks[i]?'done':''}">${x.checks[i]?'✓':i+1}</span><div><b>${title}</b><p>${explain}</p></div><span>${x.checks[i]&&i<4?badge('Verified','green'):action}</span></div>`).join('')+'</div>',
 badge(x.passed?'Verified against the books':'Checked after each save',x.passed?'green':'gold'))+
 panel(h(q.title),`<div class="pad"><p>${h(q.question)}</p><p class="caption">Use ${date(x.through,true)} through ${date(x.end,true)}. The answer follows your entries.</p><div class="row">${button('Open '+q.report,'clue')}${q.solved?badge('Correct · saved','green'):button('Check my answer','check')}</div>
 <details class="folder"><summary>Show a hint</summary><p>${h(q.hint)}</p></details>${q.tries&&!q.solved?'<p>Check the dates and try again. Your entries are unchanged.</p>':''}</div>`,badge('Extra practice · '+q.tries+' attempts'))
}
export async function step(k,go,reload,openForm,report){
 const x=S.data.exercise
 if(k==='check')return form('fieldExercise',x.challenge.title,full(note(x.challenge.question))+full(amt('Your answer · enter a number only','result')),'Check answer')
 Object.assign(S,{start:['history','clue','earnings'].includes(k)?x.through:x.start,end:x.end,range:'custom'})
 await reload()
 const set=(n,v)=>{$('dialog [name="'+n+'"]').value=v}
 if(k==='earnings')return report('Employee earnings')
 if(k==='clue')return x.challenge.report==='Employees'?go('Employees'):report(x.challenge.report)
 if(k==='bank'){
  S.bank='1000';go('Banking')
  $('form[data-action=reconcile] [name=day]').value=x.end
 }else if(k==='history')report('Monthly results')
 else if(k==='balances')report('Balance sheet')
 else{
  if(k==='receive'){
   if(x.checks[1])return
   await openForm('settle',x.invoice)
   set('ref',x.tag+'-TRANSFER')
  }else if(k==='copy')await openForm('reverse',x.duplicate)
  else {await openForm('journal');set('memo','Monthly bank service fee')}
  set('day',x.end)
 }
}
