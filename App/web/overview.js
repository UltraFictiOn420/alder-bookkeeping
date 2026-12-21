import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

import {taxPanel} from './cra.js'
export function auth(setup){
 return `<main id="main" class="welcome"><div class="welcome-brand">${brand()}<div><p class="overline">BOOKKEEPING, TOGETHER</p><h1>See where every<br>number leads.</h1><p>From your first journal entry to the month-end review. Keep client books and practice work separate.</p></div><div class="vista"></div><small>Open source &nbsp; / &nbsp; Canada + United States</small></div>
 <div class="auth"><div><div class="mobile-logo">${brand()}</div><span class="eyebrow">ALDER BOOKS &nbsp; / &nbsp; PORTABLE EDITION</span>
 <h1>${setup?'Create your account':'Welcome back'}</h1><p>${setup?'You’ll be the first user in this portable folder.':'Sign in to your private workspace.'}</p>
 <form data-action="${setup?'setup':'login'}">
 ${input('name','Username','','text','autocomplete="username" autocapitalize="none" minlength="3" maxlength="64" placeholder="e.g. jordan"')}
 ${input('password','Passphrase','','password',`minlength="12" autocomplete="${setup?'new':'current'}-password" placeholder="At least 12 characters"`)}
 ${setup?input('repeat','Confirm passphrase','','password','autocomplete="new-password"'):input('otp','Authenticator code · if enabled','','text','inputmode="numeric" autocomplete="one-time-code" data-opt')}
 <div class="error" role="alert" hidden></div>
 <button class="btn primary" type="submit">${setup?'Create account':'Sign in'} ${icon('ArrowRight')}</button></form>
 <div class="fine">${icon('LockKeyhole',16)}<div>Local evaluation build. Use fictional records. ${setup?'Keep your passphrase somewhere safe. There is no email recovery.':'Books and attachments stay in your portable folder.'}</div></div></div></div></main>`
}
export const navigation=[
 ['Overview','LayoutDashboard'],['Sales','CircleDollarSign'],['Purchases','ReceiptText'],['Banking','Landmark'],['Cheques','Printer'],['Contacts','UsersRound'],['Employees','BriefcaseBusiness'],['Payroll','HandCoins'],
 ['Accounting','NotebookPen'],['Reports','ChartNoAxesCombined'],['Tax centre','Calculator'],['Operations','Boxes'],
 ['Review','ListChecks'],['Documents','Files'],['Practice','GraduationCap']]
export function shell(content){
 const b=S.data?.book
 const nav=(x,i)=>`${i===8?'<div class="navlabel">LEDGER</div>':i===12?'<div class="navlabel">WORKSPACE</div>':''}${btn('go',x[0],x[1],S.page===x[0]?'nav active':'nav',x[0],S.page===x[0]?'aria-current="page"':'')}`
 return `<div class="layout"><aside id="navigation" aria-label="Main menu">${brand()}${b?`<button class="book-switch" title="${h(b.name)}" data-act="switch"><span class="org">${h(b.name[0].toUpperCase())}</span><span><b>${h(b.name)}</b><small>${b.practice?'Practice':'Client books'} · ${b.currency}</small></span>${icon('ChevronsUpDown',16)}</button><nav>${navigation.map(nav).join('')}</nav>`:''}
 <div class="navend">${b?[['Help','CircleHelp'],['Settings','Settings']].map(nav).join(''):''}${userMenu()}</div></aside>
 <button class="shade" data-act="menu" aria-label="Close menu"></button>
 <div class="workspace"><div class="top"><div class="row"><span class="burger">${btn('menu','','Menu','icon','','aria-label="Menu" aria-expanded="false" aria-controls="navigation"')}</span>${b?`<button data-act="search" class="search" aria-label="Search this company">${icon('Search')}<span>Search records, tools & help</span><kbd>Ctrl K</kbd></button>`:brand()}</div>
 <div class="row">${b?`<button class="mode ${b.practice?'practice':''}" data-act="switch">${icon(b.practice?'GraduationCap':'Building2')}${b.practice?'Practice mode':'Client books'}${icon('ChevronDown',14)}</button><span class="divide"></span>${square('go','CircleHelp','Help','Help')}${can()?btn('new','New entry','Plus','primary'):''}`:btn('logout','Sign out','LogOut','plain')}</div></div>
 <main id="main" tabindex="-1">${b?`<div class="mobile-company">${btn('switch',b.name,'Building2','link')}</div>`:''}${content}</main></div></div>`
}
export const period=()=>btn('period',({month:'This month',quarter:'This quarter',year:'Fiscal year',six:'Last 6 months'})[S.range]||date(S.start)+' – '+date(S.end,true),'CalendarDays','outline')
export const subt=()=>date(S.start,true)+' – '+date(S.end,true)+'  ·  '+S.data.book.currency
export function activity(lines=S.data.lines,limit=7){
 const groups=new Map()
 for(const l of lines){
  if(!groups.has(l.journal))groups.set(l.journal,{...l,value:0n})
  if(l.amount>0)groups.get(l.journal).value+=BigInt(l.amount)
 }
 return table(['Date','Transaction','Type','Reference','#Amount'],[...groups.values()].reverse().slice(0,limit).map(l=>[
 date(l.day,true),`<button class="title-link" data-act="entry" data-val="${l.journal}">${h(l.memo)}</button>`,
 badge(l.kind,['Invoice','Receipt'].includes(l.kind)?'green':['Bill','Payment','Expense'].includes(l.kind)?'gold':''),
 lineLink(l.journal),cash(l.value)]),'No entries yet. Start with an opening balance.')
}
function chart(){
 const {trend}=S.data.stats
 let d=new Date(S.start.slice(0,7)+'-01T12:00:00'),months=[]
 while(iso(d)<=S.end&&months.length<25){
  let m=iso(d).slice(0,7)
  months.push([d.toLocaleString(S.locale,{month:'short',year:S.start.slice(0,4)!==S.end.slice(0,4)?'2-digit':undefined}),...(trend[m]||[0,0]).map(BigInt)])
  d.setMonth(d.getMonth()+1)
 }
 if(months.length>24)return empty('Choose up to 24 months to see the monthly chart.')
 if(!months.some(([,a,b])=>a||b))return empty('Revenue and expenses will appear after posting.','ChartColumn')
 const values=months.flatMap(([,a,b])=>[a,b])
 const hi=values.reduce((v,x)=>x>v?x:v,0n),lo=values.reduce((v,x)=>x<v?x:v,0n)
 const unit=10n**BigInt(Math.max(0,(hi-lo).toString().length-2))
 const step=((hi-lo+unit*4n-1n)/(unit*4n))*unit
 const top=((hi+step-1n)/step)*step,bottom=-((-lo+step-1n)/step)*step
 const y=v=>Number(((top-v)*188n)/(top-bottom))+12
 const group=492/months.length,w=Math.min(23,group*.32),zero=y(0n)
 let grid='',bars=''
 for(let x=bottom;x<=top;x+=step){
  const label=x%100000n===0n&&x!==0n?String(x/100000n)+'k':x%100n===0n?String(x/100n):minor(x)
  grid+=`<text x="65" y="${y(x)+4}" text-anchor="end">${h(label)}</text><path d="M76 ${y(x)} H568" stroke="#e2e8e4" stroke-dasharray="4 4"/>`
 }
 months.forEach(([m,a,b],i)=>{
  let x=76+group*(i+.5)
  bars+=`<g><title>${h(m)} · Revenue ${cash(a)} · Expenses ${cash(b)}</title><rect x="${x-group*.45}" y="0" width="${group*.9}" height="205" fill="transparent"/>${[a,b].map((v,z)=>`<rect x="${x+(z?1.5:-w-1.5)}" y="${Math.min(zero,y(v))}" width="${w}" height="${Math.abs(zero-y(v))}" rx="4" fill="${z?'#c4b9ee':'#138774'}"/>`).join('')}${months.length<=12||i%3===0?`<text x="${x}" y="226" text-anchor="middle">${h(m)}</text>`:''}</g>`
 })
 return `<div class="chart"><svg role="img" aria-label="Monthly revenue and expenses. See Monthly results for exact figures." viewBox="0 0 580 239">${grid}${bars}</svg></div>`
}
export function pending(){
 const done=new Set(evt('Completed').map(x=>x.parent))
 return evt('Task').filter(x=>!done.has(x.id))
}
import {recoverNotice} from './guard.js'
import {classBanner} from './study.js'
export function overview(){
 const {stats:v,book:b,documents}=S.data
 const overdue=documents.filter(e=>e.kind==='Invoice'&&e.open&&e.late>0)
 const bills=documents.filter(e=>e.kind==='Bill'&&e.open)
 const tasks=pending(), rows=S.data.bankOpen.filter(x=>!x.excluded).length
 const plans=S.data.plans.filter(x=>x.next&&x.next<=iso())
 const work=[
  [overdue.length,'Overdue invoices','Sales','Clock3','coral'],[bills.length,'Bills to pay','Purchases','ReceiptText','gold'],
  [rows,'Unmatched bank rows','Banking','Landmark','blue'],[tasks.length,'Open tasks','Review','ListChecks','lilac']
 ]
 const alerts=work.map(([num,title,page,ic,cl])=>`<button class="workrow" data-act="attention" data-val="${page}"><span class="tile ${cl}">${icon(ic)}</span>${title}<b>${num}</b>${icon('ChevronRight',16)}</button>`).join('')
 const metrics=[['Cash balance',v.cash,'Wallet','Cash movement','As of '+date(S.end),''],['Receivables',v.ar,'ArrowDownLeft','Receivables aging',overdue.length+' overdue','blue'],
 ['Payables',v.ap,'ArrowUpRight','Payables aging',bills.length+' unpaid bills','gold'],['Net income',v.profit,'TrendingUp','Income statement','Selected period','lilac']]
 const periodLines=S.data.lines.filter(l=>l.day>=S.start&&l.day<=S.end)
 return heading('Overview',subt(),period())+
 (S.data.transferred?'<div class="moveBox"><div><b>Imported from Sage 50</b><p>Review opening balances, finish employee setup and search the original records.</p></div>'+btn('moveReport','Transfer record','FileText','outline')+'</div>':'')+
 (!S.data.book.practice&&!S.data.transferred&&!S.data.lines.length?btn('moveStart','Import from Sage 50','Upload','outline'):'')+classBanner()+recoverNotice()+taxPanel()+
 (plans.length?'<div class="spread">'+badge(plans.length+' scheduled entries ready for review','gold')+btn('section','Review schedules','CalendarDays','link','Accounting/Drafts & recurring')+'</div>':'')+
 (!S.data.lines.length?note('Your ledger is empty. Add an opening journal or create a contact to start invoicing.'):'')+
 `<div class="metrics">${metrics.map(([n,v,ic,r,t,cl])=>`<button class="metric" data-act="report" data-val="${r}"><div><span class="tile ${cl}">${icon(ic,18)}</span>${n}${icon('ArrowUpRight',15)}</div><strong>${cash(v)}</strong><small>${h(t)}</small></button>`).join('')}</div>
 <div class="dashgrid">${panel('Revenue & expenses',`<div class="legend"><span><i></i>Revenue <b>${cash(v.revenue)}</b></span><span><i></i>Expenses <b>${cash(v.expense)}</b></span></div>${chart()}`,btn('report','View report','ArrowUpRight','link','Monthly results'),'performance')}
 ${panel('Needs attention',`<div class="worklist">${alerts}</div>`,btn('go','Review','ArrowRight','link','Review'),'queue')}</div>
 ${panel('Recent activity',activity(periodLines,6),btn('go','All entries','ArrowRight','link','Accounting'))}
 ${b.practice?`<div class="footnote">${icon('GraduationCap')} Fictional records &nbsp; · &nbsp; ${btn('go','Continue learning','','link','Practice')}</div>`:''}`
}
