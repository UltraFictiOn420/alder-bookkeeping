import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

const catalogue=()=>S.data?.rates?.editions||[]
const current=when=>catalogue().find(t=>t.day<=when&&t.until>=when)
const setups=id=>evt('Payroll tax setup').filter(x=>x.parent==id).sort((a,b)=>b.day.localeCompare(a.day)||b.id-a.id)
const applicable=(id,on)=>setups(id).find(x=>x.day<=on&&x.day.slice(0,4)===on.slice(0,4))
const eligible=()=>S.data.book.country==='CA'&&S.data.book.currency==='CAD'
const action=(a,t,v='')=>btn(a,t,'','outline small',v)
const fmt=x=>date(x,true)
const variant=t=>'T4127 · '+t.edition+' · '+fmt(t.day)+' – '+fmt(t.until)
const cashClaim=x=>x==null?'Basic amount':cash(x)
const statusByBook=new Map()
const key=()=>S.session.user.id+'-'+S.id
const status=()=>statusByBook.get(key())
const banner=()=>{
 const job=status(),t=current(iso())
 if(job?.pending)return 'Checking Canada.ca…'
 if(job?.error)return 'Update check unsuccessful · Review rates'
 if(job?.changes?.length)return job.changes.length+' changes awaiting review'
 if(!t)return 'No supported table for today'
 return 'T4127 edition '+t.edition+' · Through '+fmt(t.until)+(job?.checked?' · Checked '+job.checked:'')
}
export function taxPanel(){
 if(!S.data.rates||!can())return ''
 return `<section class="taxbar"><div class="who"><span class="initials">${icon('Calculator',20)}</span><div><b>Canadian payroll</b><small id="rateBanner">${h(banner())}</small></div></div><div class="row">${btn('cra','CRA Tax Update','RotateCcw','outline')}${S.data.staffAccess?btn('go',S.data.book.practice?'Payroll history':'Run payroll','HandCoins','link','Payroll'):''}</div></section>`
}
function reviewPart(){
 const j=status()
 if(!j)return ''
 if(j.pending)return note('Checking the latest English T4127 publication on Canada.ca. You can close this window and keep working.')
 if(j.error)return note(j.error)+'<p>Installed versions are unchanged. For an offline check, save the full CRA HTML guide on a connected computer or import a trusted Alder export.</p>'
 return `<section class="rateReview"><div class="spread"><h3>${h(j.source)} · Edition ${j.edition}</h3>${badge(j.changes.length?j.changes.length+' changes':'Matches installed values',j.changes.length?'gold':'green')}</div>
 <p>${fmt(j.day)} – ${fmt(j.until)} · Table ${h(j.hash.slice(0,12))}</p>
 ${j.changes.length?table(['Change','Installed','Proposed'],j.changes.map(row=>row.map(h))):'<p>The supported rate values match this edition. A match does not verify tax law or payroll eligibility.</p>'}
 ${j.source==='Local import'?note('This file came from your computer. Check every change against the official publication. A file checksum cannot verify its publisher.') :''}
 ${senior()?btn('reviewRates',j.changes.length?'Review and install':'Record verification','Check','primary'):note('An owner or reviewer can check and install a table for this business.')}</section>`
}
function centre(){
 const r=S.data.rates,t=current(iso()),entries=evt('CRA tables').reverse()
 const opts=catalogue().map(x=>[x.edition,variant(x)])
 modal('CRA Tax Update',`<div id="craCentre"><div class="spread"><b>${h(S.data.book.name)}</b>${badge(t?'Installed · '+t.edition:'Update needed',t?'green':'gold')}</div>
 <p>Check the latest CRA payroll guide over HTTPS. Only public tax pages are requested. Your books and employee data stay here.</p>
 <div class="row">${btn('checkRates','Check Canada.ca','RotateCcw','primary')}${btn('importRates','Import file','Upload','outline')}${senior()?action('ratePreference','Automatic checks · '+(r.auto?'On':'Off')):''}</div>
 <div id="rateResult" aria-live="polite">${reviewPart()}</div>
 <h3>Installed for this business</h3>
 ${table(['Pay dates','Edition','Version',''],catalogue().map(x=>[fmt(x.day)+' – '+fmt(x.until),x.edition,x.revision?'#'+x.revision:'Bundled',action('seeRate','Inspect',x.edition)]))}
 <p class="caption">The pay date selects the table, including midyear changes. Coverage is limited to supported regular payroll windows. Recheck for July 2027 or an earlier correction. New formulas require a software update.</p>
 ${entries.length?'<details><summary>Installation history</summary>'+table(['Date','Source','Edition','Table ID'],entries.map(x=>[fmt(x.day),h(x.data.source),x.data.rates.edition,btn('seeRate',x.data.hash.slice(0,12),'','link','old-'+x.id)]))+'</details>':''}
 ${note('Canada only · Regular CAD wages and salaries outside Quebec. Confirm calculations before posting. No filing, banking or sales-tax changes are made here.')}
 <footer>${btn('guide','How updates work','CircleHelp','link','cra')}${btn('close','Done','','outline')}</footer></div>`,true)
}
function inspect(id){
 const old=id.startsWith('old-'),e=old?eventBy(id.slice(4)):null
 const t=old?{...e.data.rates,hash:e.data.hash}:catalogue().find(x=>x.edition==id)
 const c=t.cpp
 modal('T4127 · Edition '+t.edition,`<p>${fmt(t.day)} – ${fmt(t.until)} · ${old?'Historical':'Installed'}</p>
 <div class="row">${badge('CPP '+(c[3]/100)+'%')}${badge('CPP2 4%')}${badge('Employee EI '+t.ei[1]/100+'%')}</div>
 ${table(['Annual amounts','#Earnings limit','#Employee maximum'],[['CPP',cash(c[0]*100),cash(c[5])],['CPP2',cash(c[1]*100),cash(c[7])],['EI',cash(t.ei[0]*100),cash(t.ei[2])]])}
 <details><summary>Income brackets by province and territory</summary>${table(['Region','#Above','#Rate','#Constant'],Object.entries(t.tax).flatMap(([k,rows])=>rows.map(([threshold,bps,v])=>[k==='CA'?'Federal':h(k),cash(threshold*100),bps/100+'%',cash(v*100)])))}</details>
 <details><summary>Source and integrity</summary><p class="wrap">${h(t.url)}</p><p class="wrap">SHA-256 · ${h(t.hash)}</p></details>
 <footer>${action('cra','Back')+(!old?action('rateExport','Export for offline use',t.edition)+(senior()?action('rateRestore','Review bundled version',t.edition):''):'')}</footer>`,true)
}
function refresh(){
 if($('#rateBanner'))$('#rateBanner').textContent=banner()
 if($('#rateResult'))$('#rateResult').innerHTML=reviewPart()
}
async function check(){
 const who=key(),id=S.id
 if(status()?.pending)return
 statusByBook.set(who,{pending:true});refresh()
 try{
  let job=await api('checkRates',{book:id})
  for(let i=0;job.pending&&i<100;i++){
   await new Promise(resolve=>setTimeout(resolve,750))
   if(!S.session.user||who!==key())return
   job=await api('ratePoll',{book:id,token:job.token})
  }
  if(job.pending)throw Error('The check took too long. Review the guide or retry.')
  statusByBook.set(who,{...job,checked:iso()})
 }catch(e){statusByBook.set(who,{error:e.message})}
 finally{
  if(S.session.user&&who===key()){refresh();if(!$('#craCentre'))toast(banner())}
  else statusByBook.delete(who)
 }
}
export function automaticCheck(){
 if(!S.session.user){statusByBook.clear();return}
 if(!S.data?.rates?.auto||!can())return
 const k='cra-checked-'+key()
 if(sessionStorage.getItem(k)!==iso()){
  sessionStorage.setItem(k,iso());void check()
 }
}
export function taxFile(id){
 if(!eligible())return ''
 const p=S.data.staff.find(p=>p.id==id)
 if(p.region==='QC')return note('Quebec payroll requires separate source deductions. Use the verified manual register.')
 const list=setups(id)
 return `<h3>Canadian payroll elections</h3>${list.length?table(['From','Region','Periods','Federal TD1','Regional TD1','#Extra tax',''],list.map(x=>[fmt(x.day),x.data.region,x.data.periods,cashClaim(x.data.federalClaim),cashClaim(x.data.regionClaim),cash(x.data.additionalTax),action('record','Details',x.id)])):note('Add the actual TD1 amounts and opening balances to enable automatic calculations. New settings apply by pay date within one calendar year.')}
 <div class="row">${btn('taxSetup','Set up deductions','Calculator','primary',p.id)}${action('cra','CRA Tax Update')}</div>`
}
function taxSetup(id){
 const p=S.data.staff.find(x=>x.id==id)
 if(!p)return modal('Employee required',note('Choose a Canadian employee first.')+action('go','Employees','Employees'))
 const ids=evt('Pay detail').filter(e=>e.parent===p.id&&!S.data.cancelled.includes(e.id)&&e.day.startsWith(iso().slice(0,4)))
 const from=ids.length?iso():iso().slice(0,4)+'-01-01'
 const count={Weekly:52,Biweekly:26,'Twice monthly':24,Monthly:12}[p.cycle]
 const optional=(k,l)=>amt(l,k,'',true)
 const elected=(k,label)=>select(k,label,['Standard','Exempt'])
 form('taxSetup','Canadian deductions · '+p.first+' '+p.last,hidden('id',id)+full(note(p.region+' · '+p.cycle+' · Regular CAD payroll. Select the first pay date covered by these settings. A new calendar year needs new settings.'))+
 input('day','Effective from',from,'date')+select('periods','Pay periods this year',count>24?[count,count+1]:[count])+
 full('<h3>Personal tax credits</h3><p class="caption">Blank uses the basic personal amount. Enter 0 to claim no credits. Use claim amounts in dollars, never code numbers.</p>')+
 optional('federalClaim','Federal TD1 claim')+optional('regionClaim',p.region+' claim amount')+optional('additionalTax','Extra tax per pay')+
 (p.region==='ON'?input('onDependants','Ontario dependant units',0,'number','min="0" max="99"'):'')+elected('cppStatus','CPP eligibility')+elected('eiStatus','EI eligibility')+
 full(note('Exempt means exempt for the full year. Use manual amounts for changes in CPP eligibility, interprovincial transfers, special EI premiums and other exceptions.'))+
 full('<h3>Opening balances with this employer</h3><p class="caption">Enter calendar-year totals through the day before the effective date, including earlier Alder pay. January 1 starts at zero. Alder adds only later pay dates.</p>')+
 optional('pensionable','Pensionable earnings')+optional('insurable','Insurable earnings')+optional('cpp','Employee CPP')+optional('cpp2','Employee CPP2')+optional('ei','Employee EI')+optional('firmEI','Employer EI')+
 full(input('note','Source or reason for change','','text','data-opt maxlength="180"'))+
 full('<label class="check"><input type="checkbox" name="checked" value="yes" required>I checked the forms, region, eligibility and opening figures.</label>'),'Save payroll settings',true)
}
export function taxRow(p){
 if(!eligible()||p.region==='QC')return ''
 const has=applicable(p.id,iso())
 return full(`<div class="calcmode">${select('calc','Deductions',[['manual','Enter approved register'],['cra','Calculate with CRA formulas']],has?'cra':'manual')}<p data-cra-summary></p></div>`)+
 `<div class="full" data-benefit hidden>${amt('Taxable non-cash benefit · pensionable, outside EI','benefit','',true)}<small>Cash earnings are assumed taxable, pensionable and insurable unless exempt. This field changes the calculation only. Record benefit costs separately.</small></div>`
}
export function toggleRow(row,p,payDate){
 const choice=$('[name=calc]',row)
 if(!choice)return
 const conf=applicable(p.id,payDate),automatic=choice.value==='cra',t=current(payDate)
 choice.dataset.setup=conf?.id||''
 $('[data-cra-summary]',row).textContent=automatic?(!conf?'Missing payroll setup. Go to Employees → Pay & tax first.':!t?'No table for this pay date.':variant(t)+' · '+conf.data.region+' · '+conf.data.periods+' pays. Review the calculation before posting.'):'Manual deductions and employer amounts come from your payroll register.'
 $('[data-benefit]',row).hidden=!automatic
 for(const ctl of all('fieldset input',row)){
  const k=ctl.name,limit=['otherPay','adjustment'].includes(k)||/^(employee|employer)_/.test(k)&&!['employee_Benefits','employee_Other','employer_Other'].includes(k)
  if(!limit&&k!=='benefit')continue
  ctl.disabled=k==='benefit'?!automatic:automatic
  ctl.closest('label').hidden=ctl.disabled
 }
}
export function calcChoice(row){
 const choice=$('[name=calc]',row)
 if(!choice||choice.value!=='cra')return {}
 if(!choice.dataset.setup)throw Error('Set up the employee’s Canadian deductions for the selected pay date first.')
 return {calc:'cra',setupVersion:choice.dataset.setup}
}
export function receipt(d){
 const t=d.cra
 if(!t)return ''
 return `<details class="calcslip"><summary>Calculation · CRA T4127 edition ${t.edition} · ${h(d.region)}</summary><p>${fmt(t.effective)} – ${fmt(t.through)} · ${t.periods} periods · Table ${h(t.fingerprint.slice(0,12))}</p>
 ${table(['Calculation inputs','#CAD'],[['Federal claim',t.federalClaim],['Regional claim',t.regionClaim],['Taxable benefit',t.benefit],['Pensionable pay',t.pensionable],['Insurable pay',t.insurable],['CPP exemption',t.cppExemption],['Enhanced CPP deduction',t.enhancedCPP],['Annualized taxable income',t.annualTaxable],['Extra tax within federal amount',t.additionalTax],['Earlier employee CPP',t.prior.cpp],['Earlier employee CPP2',t.prior.cpp2],['Earlier EI',t.prior.ei]].map(([k,v])=>[k,cash(v)]))}</details>`
}
export function craInput(el,p){
 if(el.dataset.action==='installRates'){
  const j=status();if(!j||j.token!==p.token)throw Error('Reopen the table review.')
  p.hash=j.hash;p.previous=j.previous
 }
}
export async function importTable(el){
 const file=$('[type=file]',el).files[0]
 if(!file||file.size>3000000)throw Error('Choose a full English guide or rate file up to 3 MB.')
 const job=await api('rateImport',{edition:el.elements.edition.value,content:await file.text()})
 statusByBook.set(key(),job);centre()
}
export function rateDone(a){
 if(a==='installRates'){statusByBook.delete(key());centre()}
 if(a==='ratePreference')centre()
}
export async function craAction(a,v){
 switch(a){
 case 'taxSetup':taxSetup(v);break
 case 'cra':centre();break
 case 'checkRates':void check();break
 case 'seeRate':inspect(v);break
 case 'rateExport':{const file=await api('rateExport',{edition:v});download(JSON.stringify(file,null,2),'Alder-T4127-'+v+'.json','application/json');break}
 case 'importRates':form('rateImport','Review an offline update',full(select('edition','Effective window',catalogue().map(x=>[x.edition,variant(x)]),current(iso())?.edition))+full('<label>English CRA guide, Table 8.1 CSV or Alder export<input type="file" name="rateFile" accept=".html,.htm,.json,.csv" required></label>')+full(note('Use the full English T4127 HTML publication saved from Canada.ca. A Table 8.1 CSV updates only income brackets. All other inputs in that mode use the bundled edition. Review the source and changes.')),'Check file');break
 case 'rateRestore':statusByBook.set(key(),await api('rateRestore',{edition:v}));centre();break
 case 'ratePreference':form('ratePreference','Online checks',full(select('enabled','Check for new CRA payroll data',[['no','Only when I click Check Canada.ca'],['yes','Once a day when opening this business in this tab']],S.data.rates.auto?'yes':'no'))+full(note('Alder requests only public tax guides. A reviewer or owner approves changes. No background service is installed.')),'Save preference');break
 case 'reviewRates':{
  const j=status()
  form('installRates','Confirm T4127 edition '+j.edition,hidden('token',j.token)+full(note(j.source+' · '+fmt(j.day)+' to '+fmt(j.until)+' · '+j.changes.length+' changes. Earlier postings keep the original calculation.'))+full('<label class="check"><input name="confirm" type="checkbox" required value="yes">I verified the source, effective dates, formula compatibility and values.</label>'),'Save verified edition');break}
 default:return false
 }
 return true
}

