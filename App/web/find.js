import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {pages,allowed} from './reference.js'
import {helpIndex,norm} from './help.js'
const moneyKeys=new Set('fee amount value net gross opening ending movement carrying cost residual charge principal interest tax recovery taxValue use recover original gain cash withheld extra otherPay adjustment otPay base leavePay otRate discountAmount price'.split(' '))
const hourKeys=new Set('standard openingSick openingVacation regular overtime vacation sick hours vacationCredit sickCredit sickBalance vacationBalance'.split(' '))
const excluded=new Set(['bankLast','govLast','bytes','password','secret'])
const formats=(val,k,parent,obj)=>typeof val==='number'&&(moneyKeys.has(k)||['employee','employer'].includes(parent)||k==='rate'&&obj.basis)?'money':typeof val==='number'&&hourKeys.has(k)?'hours':''
const titles={otRate:'Overtime rate',employee:'Employee deductions',employer:'Employer contributions',extra:'Employer cost',withheld:'Deductions',ref:'Reference',tag:'Dimension',sku:'SKU',govLast:'Government ID ending',bankLast:'Account ending'}
const title=k=>titles[k]||k.replace(/([A-Z])/g,' $1').replace(/^./,s=>s.toUpperCase())
function flatten(d,privateInfo=false,parent='',prefix='',result=[]){
 for(const [key,val] of Object.entries(d||{})){
  if((excluded.has(key)&&!privateInfo)||val===null||val==='')continue
  const label=prefix+(Array.isArray(d)?'#'+(Number(key)+1):title(key))
  if(typeof val==='object'){flatten(val,privateInfo,key,label+' · ',result);continue}
  const kind=formats(val,key,parent,d)||(['qty','discount'].includes(key)&&typeof val==='number'?'decimal':'')
  result.push([label,kind?minor(val)+(kind==='hours'?' h':''):typeof val==='boolean'?val?'Yes':'No':String(val)])
 }
 return result
}
export const sourceData=d=>table(['Field','Value'],flatten(d,true).map(([k,v])=>[h(k),'<span class="wrap">'+h(v)+'</span>']))
const words=(d)=>flatten(d).flat().join(' ')
const dateText=s=>s?String(s)+' '+date(s,true):''
const shortcuts={Invoice:'document',Expense:'document',Bill:'document',Employee:'profile',Rule:'ruleview','Pay detail':'stub',Payroll:'batch',Customer:'contactView',Supplier:'contactView',Template:'planView',Order:'orderView'}
function destination(e){
 if(e.kind==='Payroll'&&!S.data.staffAccess)return ['entry',e.journal]
 return [shortcuts[e.kind]||'record',e.id]
}
function eventLink(e,label){
 const [a,id]=destination(e)
 return btn(a,label||e.kind+' '+(e.ref||'#'+e.id),'','link',id)
}
export function recordView(id){
 const e=eventBy(id),d=e.data,parent=eventBy(e.parent),children=S.data.events.filter(x=>x.parent===e.id)
 const person=S.data.staff.find(p=>p.id===e.parent),t=S.data.timeRows.find(x=>x.id===e.id)
 const extras=[]
 if(e.journal)extras.push(lineLink(e.journal))
 if(parent)extras.push(eventLink(parent,person?person.first+' '+person.last:''))
 if(e.kind==='Task'&&!children.some(x=>x.kind==='Completed')&&can())extras.push(btn('complete','Complete task','Check','primary',id))
 if(t?.status==='Pending'&&S.data.staffAccess)extras.push(btn('timeDecision','Review time','Check','primary',id))
 if(['File','Personnel file'].includes(e.kind))extras.push(btn('download','Download','Download','primary',id))
 if(d.bank&&ac(d.bank))extras.push(btn('bankView','Open bank','Landmark','outline',d.bank))
 if(e.kind==='Pay cancellation')extras.push(btn('stub','Pay stub','','outline',d.detail))
 if(e.kind==='Attempt')extras.push(btn('lesson','Open lesson','','outline',d.id))
 const actor=S.data.members.find(x=>x.id===e.actor)
 modal(e.kind+' · '+(e.ref||d.name||d.topic||'#'+e.id),`<p>${date(e.day,true)} · ${h(actor?.name||'User '+e.actor)} ${t?badge(t.status):''}</p>${sourceData(d)}${children.length?'<h3>Related records</h3><div class="row">'+children.map(y=>eventLink(y)).join('')+'</div>':''}<footer>${extras.join('')}${btn('print','Print','Printer','outline')}</footer>`,true)
}
const alias={
 vendor:'supplier',vendors:'supplier',customer:'customer',suppliers:'supplier',clients:'customer',client:'customer',employees:'employee',staff:'employee',paycheck:'pay',paycheque:'pay',paystub:'stub',payslip:'stub',stubs:'stub',salary:'salary',wages:'pay',estimates:'quote',estimate:'quote',invoices:'invoice',bills:'bill',expenses:'expense',accounts:'account',debtors:'receivables',creditors:'payables',centre:'center',deposits:'deposit',payments:'payment',receipts:'receipt',stock:'inventory',matcher:'match',reconciliation:'reconcile',purchases:'purchase',timesheets:'timesheet',check:'cheque',backup:'backup',revenue:'income',reports:'report',personnel:'employee',gst:'gst',hst:'hst',orders:'order'
}
function clean(s){
 return norm(s).replace(/\bp l\b/g,'profit loss').replace(/\ba r\b/g,'receivables').replace(/\ba p\b/g,'payables').replace(/\b(\d+)\.00\b/g,'$1').replace(/\b[a-z]+\b/g,k=>alias[k]||k)
}
function build(){
 const items=[],D=S.data,lookup=new Map(D.events.map(x=>[x.id,x])),accounts=new Map(D.accounts.map(x=>[x.code,x.name])),people=new Map(D.staff.map(p=>[p.id,p]))
 const put=(cat,label,desc,a,v,extra='',bonus=0)=>items.push({cat,label,desc,a,v,head:clean(label),body:clean([cat,label,desc,extra].join(' ')),bonus})
 if(D.transferred&&owner())put('Go to','Transfer record','Search original records and compare opening totals','moveReport','','Sage Simply Accounting undo migration imported history',12)
 for(const [page,keys] of pages)put('Go to',page,'Open workspace','go',page,keys,5)
 for(const [where,tab] of [['Accounting','Drafts & recurring'],['Accounting','Chart of accounts'],['Accounting','Audit trail'],['Employees','Timesheets'],['Employees','Personnel files'],['Employees','Leave balances'],['Payroll','Pay stubs'],['Payroll','Remittances'],['Payroll','Time approval']]){
  if(where==='Accounting'||D.staffAccess)put('Go to',tab,where,'section',where+'/'+tab,'',6)
 }
 for(const g of helpIndex()){
  if(g.route&&allowed(g)&&!['go','section','report','search'].includes(g.route.split('~')[0])){
   const [a,v]=g.route.split('~')
   put('Actions',g.title,g.group,a,v,g.keywords,12)
  }
  put('Help',g.title,g.group+' · '+g.steps[0],'guide',g.id,[g.keywords,...g.steps,g.example,g.check].join(' '),-2)
 }
 if(D.rates&&can())for(const t of D.rates.editions)put('Actions','T4127 edition '+t.edition,t.day+' to '+t.until,'seeRate',String(t.edition),'CRA payroll tax tables CPP EI Canada '+t.hash,7)
 for(const x of D.cheques?.register||[])put('Records','Cheque #'+x.serial+' · '+x.payee,x.day+' · '+cash(x.amount)+' · '+x.state,'stockDetail',x.id,[x.ref,x.memo,x.kind,x.bank,x.reason,'check',minor(x.amount)].join(' '),13)
 for(const w of D.unfinished||[])put('Records',w.fields.ref||'Untitled '+w.kind,'Unfinished '+w.kind.toLowerCase()+' · '+(w.fields.memo||w.items[0]?.item||'Resume editing'),'resumeWork',w.workId,['draft unfinished resume',w.kind,...Object.values(w.fields),...w.items.map(r=>r.item)].join(' '),13)
 for(const plan of D.plans)put('Records',plan.name,plan.kind+' · '+plan.frequency+' · '+(plan.next||'Closed'),'planView',plan.id,'repeat draft recurring schedule',10)
 for(const b of S.session.books)put('Settings',b.name,b.id===S.id?'Current business · Settings':'Switch business · '+b.currency,b.id===S.id?'go':'choose',b.id===S.id?'Settings':b.id,b.id===S.id?words(D.book):b.region)
 for(const m of D.members)put('Settings',m.name,m.role+' · Company access','go','Settings','role login member account')
 for(const p of D.staff)put('People',p.first+' '+p.last+' · '+p.code,[p.job,p.department,p.status].filter(Boolean).join(' · '),'profile',p.id,'employee staff '+words(p),16)
 for(const x of D.events.filter(y=>['Customer','Supplier'].includes(y.kind)))put('People',x.ref+' · Statement',x.kind+' · '+date(S.end,true),'statement',x.id,'balance owing open payments',3)
 for(const a of D.accounts)put('Accounts',a.code+' · '+a.name,a.kind+' · '+cash(D.balances[a.code]),'accountDetail',a.code,'account ledger '+a.control+' '+minor(D.balances[a.code]),6)
 const groups=new Map()
 for(const l of D.lines){
  if(!groups.has(l.journal))groups.set(l.journal,{l,amount:0n,terms:[]})
  const bucket=groups.get(l.journal)
  if(l.amount>0)bucket.amount+=BigInt(l.amount)
  bucket.terms.push(l.tag,l.code,accounts.get(l.code),minor(l.amount),l.amount>0?'debit':'credit')
 }
 for(const {l,amount,terms} of [...groups.values()].reverse()){
  put('Journals','J'+String(l.journal).padStart(4,'0')+' · '+l.memo,date(l.day,true)+' · '+l.kind+' · '+cash(amount),'entry',l.journal,['J'+l.journal,l.day,minor(amount),l.author,...terms].join(' '),4)
 }
 const active=new Map(D.documents.map(x=>[x.id,x]))
 for(const e of [...D.events].reverse()){
  const d=e.data,par=lookup.get(e.parent),p=people.get(e.parent),[a,id]=destination(e)
  if(e.kind==='Employee')continue
  const label=[d.kind,(e.kind==='Bank row'&&d.reference)||e.ref||d.topic,d.name||d.memo||p&&p.first+' '+p.last].filter(Boolean).join(' · ')
  const cat=({Invoice:'Sales & bills',Bill:'Sales & bills',Expense:'Sales & bills',Payment:'Sales & bills',Credit:'Sales & bills',Customer:'People',Supplier:'People',Order:'Sales & bills',File:'Files','Personnel file':'Files','Bank row':'Bank',Reconciliation:'Bank',Task:'Tasks',Completed:'Tasks',Rule:'Tax',Approval:'Tax','Pay detail':'Payroll','Time record':'Payroll',Payroll:'Payroll',Remittance:'Payroll'})[e.kind]||(p?'People':'Records')
  const doc=active.get(e.id)
  const amt=d.gross??d.amount??d.original??d.value
  const extra=[words(d),...(['Customer','Supplier'].includes(e.kind)?D.events.filter(y=>y.parent===e.id&&y.kind==='Contact update').map(y=>words(y.data)):[]),e.day,'#'+e.id,par?.ref,p?.code,e.journal?'J'+e.journal:'',doc?(doc.open?doc.late>0?'overdue open unpaid':'open unpaid':'paid settled')+' '+minor(doc.open):'',e.kind==='Pay detail'?'pay stub salary take home pay '+lookup.get(d.batch)?.ref:'',e.kind==='Time record'?'timesheet '+D.timeRows.find(t=>t.id===e.id)?.status:'',e.kind==='Payment'&&par?.kind==='Invoice'?'receipt':''].join(' ')
  put(cat,e.kind+' · '+(label||'#'+e.id),[date(e.day,true),par?.ref,amt!=null?cash(amt,d.currency):'',e.journal?'J'+e.journal:''].filter(Boolean).join(' · '),a,id,extra,8)
 }
 for(const [k,r] of Object.entries(D.reports)){
  put('Reports',k,'Open report · '+date(S.end,true),'report',k,r.columns.join(' ')+' '+(r.note||'')+(k==='Income statement'?' profit loss pnl p&l':''),9)
  for(const [i,row] of r.rows.entries()){
   const data=row.map((x,j)=>D.moneyColumns.includes(r.columns[j])?minor(x):String(x??'')).join(' · ')
   put('Report rows',k+' · '+data.slice(0,85),'Report row '+(i+1)+' · '+date(S.end,true),'reportRow',k+'|'+i,data+' '+r.columns.join(' '),-10)
  }
 }
 for(const a of D.audit)put('History',a.action+' · '+a.detail,a.name+' · '+a.stamp,'auditView',a.id,'audit trail '+a.id,-6)
 if(D.payday){
  for(const [key,title,desc] of samples)put('Practice',title+' · example',desc,'practiceExample',key,'training exercise practice prefilled example',1)
  put('Practice','Run practice payroll','Prepared timesheets and pay register','payRun','','practice payday earnings deductions wages ready',9)
  put('Practice','Practise a task','Sample customers, suppliers, sales and employees','go','Practice','training examples sample company',9)
 }
 for(const l of D.lessons)put('Lessons',l.title,l.question,'lesson',l.id,'Practice '+l.choices.join(' '))
 return items
}
function similar(a,b){
 if(a.length<4||Math.abs(a.length-b.length)>1)return false
 if(a.length>b.length)return similar(b,a)
 let i=0
 while(i<a.length&&a[i]===b[i])i++
 if(b.length>a.length)return a.slice(i)===b.slice(i+1)
 return a.slice(i+1)===b.slice(i+1)||a[i]===b[i+1]&&a[i+1]===b[i]&&a.slice(i+2)===b.slice(i+2)
}
let items=[],category='All',limit=30,selected=0
export function clearFind(){items=[]}
export function openFind(){
 items=build();category='All';limit=30
 modal('Search records, tools & help',`<div class="helpinput finder">${icon('Search',22)}<input type="search" autocomplete="off" autofocus aria-label="Find records" placeholder="Name, amount, date, reference, action or question" id="global"></div><p class="caption">${h(S.data.book.name)} · All record dates · Report rows use your selected period</p><div id="choices" class="tabs"></div><p id="matchcount" aria-live="polite"></p><div id="results" class="results"></div><small>↑ ↓ to select &nbsp; · &nbsp; Enter to open &nbsp; · &nbsp; Esc to close</small>`,true)
 searchRecords('');$('#global').focus()
}
export function searchRecords(value,mode=''){
 if(mode==='more')limit+=60
 else limit=30
 if(mode&&mode!=='more')category=mode
 const phrase=clean(value)
 const split=phrase.split(' ').filter(x=>x&&!['how','do','to','my','i','where','is','a','the','can','find','an'].includes(x))
 let fuzzy=false
 const get=loose=>{
  const result=[]
  for(const item of items){
   const {head,body}=item
   if(loose?!split.every(x=>body.includes(x)||head.split(' ').some(y=>similar(x,y))):!split.every(x=>body.includes(x)))continue
   let score=item.bonus+(head===phrase?120:head.startsWith(phrase)?80:head.includes(phrase)?58:split.every(x=>head.includes(x))?43:body.includes(phrase)?16:0)
   if(phrase&&/\b(how|where|help|why)\b/i.test(value)&&item.cat==='Help')score+=45
   if(!phrase)score=({['Go to']:100,Actions:80,People:60,Reports:50})[item.cat]||0
   result.push({item,score})
  }
  return result.sort((a,b)=>b.score-a.score)
 }
 let results=get(false)
 if(phrase&&!results.length){results=get(true);fuzzy=true}
 const counts=new Map()
 for(const {item:x} of results)counts.set(x.cat,(counts.get(x.cat)||0)+1)
 $('#choices').innerHTML=['All',...new Set([...counts.keys(),...(category==='All'?[]:[category])])].map(c=>btn('findCategory',c+(c==='All'?'':' '+(counts.get(c)||0)),'',category===c?'on':'',c)).join('')
 const matches=results.filter(({item:x})=>category==='All'||category===x.cat)
 $('#matchcount').textContent=matches.length+(fuzzy?' approximate matches':' results')+(matches.length>limit?' · Showing '+limit:'')
 $('#results').innerHTML=matches.slice(0,limit).map(({item:x},i)=>`<button class="found ${i?'':'chosen'}" data-act="${h(x.a)}" data-val="${h(x.v)}"><div><b>${h(x.label)}</b><small>${h(x.desc)}</small></div>${badge(x.cat)}</button>`).join('')+(matches.length>limit?btn('more','Show more','ChevronDown','outline'):'')||empty('No match here. Try All, fewer words, another business or a reference number.')
 selected=0
 $('#results').scrollTop=0
}
export function findKeys(e){
 if(e.target.id!=='global'||!['ArrowDown','ArrowUp','Enter'].includes(e.key))return
 const rows=all('.found');e.preventDefault()
 if(!rows.length)return
 if(e.key==='Enter'){rows[selected].click();return}
 rows[selected].classList.remove('chosen')
 selected=(selected+(e.key==='ArrowDown'?1:rows.length-1))%rows.length
 rows[selected].classList.add('chosen');rows[selected].scrollIntoView({block:'nearest'})
}
export function reportRow(v){
 const [name,i]=v.split('|'),r=S.data.reports[name],row=r.rows[+i]
 const fields=r.columns.map((k,j)=>[h(k),k==='Journal'?lineLink(row[j]):k==='Account'&&row[j]?btn('accountDetail',row[j],'','link',row[j]):S.data.moneyColumns.includes(k)?cash(row[j]):h(row[j])])
 modal(name,`<p>${date(S.start,true)} – ${date(S.end,true)}</p>${table(['Column','Value'],fields)}<footer>${btn('report','Open report','FileText','primary',name)}</footer>`)
}

import {samples} from './training.js'
