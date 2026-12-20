import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

const stocks=()=>S.data.cheques
const bank=()=>bankList().find(x=>x[0]===S.chequeBank)?.[0]||bankList()[0]?.[0]
const layout=k=>stocks().layouts[k]||{template:'Letter · three equal panels',layout:'Top',dateStyle:'YYYYMMDD'}
const item=id=>stocks().register.find(x=>x.id==id)
const sel=()=>all('[data-stock]:checked').map(x=>x.value).join(',')
const chosen=(v,ready=false)=>{
 const ids=String(v).split(',').filter(Boolean)
 if(!ids.length||ids.length>40)throw Error('Select 1 to 40 payments.')
 const rows=ids.map(id=>ready?stocks().ready.find(x=>x.source==id):item(id))
 if(rows.some(x=>!x||x.bank!==rows[0].bank))throw Error('Select payments from the same account.')
 return rows
}
const check=s=>full(`<label class="check"><input type="checkbox" name="verified" value="yes" required>${h(s)}</label>`)
const summary=rows=>table(['Number','Payee','Reference','Date','#Amount'],rows.map(x=>[x.serial||'–',h(x.payee),h(x.ref),x.day,cash(x.amount)]))+'<p><b>'+rows.length+' sheet(s) · '+cash(totals(rows,x=>x.amount))+'</b> · '+h(ac(rows[0].bank).name)+'</p>'
const state=x=>badge(x.state,x.state==='Printed'?'green':x.state==='Void'?'red':'gold')+(x.cleared?' '+badge('Reconciled'):'')
const act=(a,t,v='')=>btn(a,t,'','outline small',v)
export function chequePage(){
 const data=stocks(),k=bank(),reg=S.tab==='Register'
 const title=heading('Cheques','Print a posted disbursement on pre-numbered stock.',btn('guide','Print guide','CircleHelp','link','cheques')+btn('report','Cheque register','FileText','outline','Cheque register'))
 if(!k||!data)return title+note('A ledger bank account is required to prepare a cheque.')
 const cfg=layout(k)
 const filtered=x=>x.bank===k&&[x.payee,x.day,x.ref,x.kind,x.state,x.memo,x.serial,minor(x.amount)].join(' ').toLowerCase().includes(S.query.toLowerCase())
 const ready=data.ready.filter(filtered).sort((a,b)=>a.day.localeCompare(b.day)||a.source-b.source)
 const register=data.register.filter(filtered).sort((a,b)=>b.serial-a.serial)
 const tick=(x,reg)=>can()&&(!reg||(!x.cleared&&['Reserved','Print requested'].includes(x.state)))?`<input type="checkbox" class="stockTick" data-stock value="${reg?x.id:x.source}" aria-label="Select ${h(x.payee)} ${x.serial||h(x.ref)}">`:''
 const strip=`<div class="stockTools">${select('chequeBank','Paying account',bankList(),k,'id="chequeBank"')}<div><b>${h(cfg.template)}</b><small>${cfg.layout} · ${cfg.dateStyle} · Last number ${data.last[k]||'—'}</small></div><div class="row">${can()?act('chequeLayout','Adjust layout',k):''}${act('testStock','Test alignment',k)}</div></div>`
 const search=`<div class="filter">${icon('Search',16)}<input type="search" id="query" value="${h(S.query)}" placeholder="Payee, number, reference" aria-label="Filter payments"></div>`
 const buttons=!can()?'':reg?act('finishStock','Mark printed')+btn('prepareStock','Print selected','Printer','primary'):btn('reserveStock','Assign numbers','Printer','primary')
 return title+strip+tabs(['Ready to number','Register'],reg?'Register':'Ready to number')+
 (reg?panel('Cheque history',table(['','Number','Date','Payee','Source','#Amount','Status',''],register.map(x=>[tick(x,true),btn('stockDetail','#'+x.serial,'','link',x.id),x.day,h(x.payee),h(x.ref),cash(x.amount),state(x),act('stockDetail','Details',x.id)]),'No cheque numbers match this account and filter.'),search+buttons):
 panel('Posted payments',table(['','Date','Payee','Type','Source','#Amount','Journal'],ready.map(x=>[tick(x,false),x.day,h(x.payee),h(x.kind),h(x.ref),cash(x.amount),lineLink(x.journal)]),'No eligible payments. Post a paid expense, supplier bill payment or payroll using Cheque. Check the bank and filter.'),search+buttons))+
 note(reg?'Print only on unused matching stock. Confirm printing after inspecting the paper. A void retires the number. It does not cancel a payment at the bank or reverse a journal.':'Only select payments you intend to pay by cheque. Exclude transfers, cash and payments already made. Matching a statement locks the payment. Printing never posts another journal.')+
 (S.data.book.practice?note('Practice mode · Each printed sheet will be marked VOID.'):'')
}
function settings(k){
 const cfg=layout(k)
 const adjustment=(id,label)=>input(id,label,minor(cfg[id]||0),'number','min="-10" max="10" step=".01"')
 const pair=(prefix,label)=>adjustment(prefix+'X',label+' · right (mm)')+adjustment(prefix+'Y',label+' · down (mm)')
 form('chequeLayout','Cheque layout · '+ac(k).name,hidden('bank',k)+full(input('template','Layout name',cfg.template,'text','maxlength="65"'))+
 select('layout','Cheque position',['Top','Middle','Bottom'],cfg.layout)+select('dateStyle','Date boxes',['YYYYMMDD','DDMMYYYY','MMDDYYYY'],cfg.dateStyle)+
 full(note('US Letter, portrait, three equal panels with preprinted bank details and numbers. Negative values move left or up. An individual offset adds to the overall shift.'))+pair('shift','All cheque fields')+
 full('<details><summary>Adjust individual fields</summary><div class="fields">'+[['date','Date'],['name','Payee'],['amount','Amount'],['words','Written amount'],['memo','Memo']].map(([k,t])=>pair(k,t)).join('')+'</div></details>')+
 full('<p>Save, then print a plain-paper alignment sheet at 100% before loading stock. Each paying account has its own settings.</p>'),'Save layout',true)
}
function reserve(v){
 const rows=chosen(v,true),k=rows[0].bank
 form('issueCheques','Reserve cheque numbers',hidden('bank',k)+hidden('ids',v)+full(summary(rows))+full(input('serial','First printed stock number',String((stocks().last[k]||0)+1),'text','inputmode="numeric" pattern="[1-9][0-9]{0,8}"'))+
 full(note('Numbers follow the displayed order. Enter 1 to 9 digits without leading zeros. Preprinted numbers stay on the stock.'))+
 check('I checked the bank, unused numbers and payees. These posted amounts still need payment by cheque.'),'Reserve and review',true)
}
function prepare(v){
 const rows=chosen(v)
 if(rows.some(x=>x.cleared||!['Reserved','Print requested'].includes(x.state)))throw Error('Choose unused, open cheque numbers.')
 const retry=rows.some(x=>x.state==='Print requested')
 form('chequeState',retry?'Retry an interrupted print':'Check stock before printing',hidden('ids',v)+hidden('status','Print requested')+full(summary(rows))+
 full(note('Load matching numbers in the order shown. Use portrait Letter at 100% with headers and footers off. This records a print request before the print window opens.'))+
 (retry?full(input('reason','Why is the original stock still unused?','','text','maxlength="180"')):'')+
 check('These exact sheets are aligned and unused. No copy of these cheques has been issued.'),'Open print window',true)
}
function finish(v,voided=false){
 const rows=chosen(v)
 if(!voided&&rows.some(x=>x.state!=='Print requested'))throw Error('Only confirm numbers that have a print request.')
 form('chequeState',voided?'Void this cheque number':'Confirm printed cheques',hidden('ids',v)+hidden('status',voided?'Void':'Printed')+full(summary(rows))+
 (voided?full(note('This action retires the number. Stop or cancel the payment separately if needed. The posted entry remains. Use Ready to number for a replacement.'))+
 full(input('reason','Reason for voiding','','text','maxlength="180"'))+check('The original is destroyed or otherwise unusable and I checked any bank cancellation.'):
 check('I inspected the output, including date, name, amounts and stock numbers.')),(voided?'Void number':'Mark printed'),true)
}
function detail(id){
 const x=item(id)
 if(!x)throw Error('Reopen the cheque register.')
 const log=S.data.events.filter(e=>['Cheque action','Payroll cheque action'].includes(e.kind)&&e.parent==id)
 const change=can()&&!x.cleared&&!['Void','Reversed'].includes(x.state)
 const later=stocks().register.find(e=>e.replacement==id)
 modal('Cheque #'+x.serial,summary([x])+state(x)+'<p>'+h(x.memo)+'</p>'+
 (x.replacement?act('stockDetail','Replaces #'+item(x.replacement).serial,x.replacement):'')+
 (later?act('stockDetail','Replaced by #'+later.serial,later.id):'')+
 table(['Recorded','Action','Reason'],[[eventBy(id).day,'Reserved',''],...log.map(e=>[e.day,h(e.data.status),h(e.data.reason)])])+
 '<footer>'+lineLink(x.journal)+(x.pay?act('stub','Pay stub',x.source):'')+(change?act('voidStock','Void number',id)+(x.state==='Print requested'?act('finishStock','Mark printed',id):'')+
 (x.state!=='Printed'?act('prepareStock',x.state==='Reserved'?'Print':'Retry print',id):''):'')+'</footer>',true)
}


const small=['','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen']
const tens=['','','twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety']
function words(n){
 if(n<20)return small[n]
 if(n<100)return tens[Math.floor(n/10)]+(n%10?'-'+small[n%10]:'')
 for(const [base,label] of [[1e9,'billion'],[1e6,'million'],[1000,'thousand'],[100,'hundred']]){
  if(n>=base)return words(Math.floor(n/base))+' '+label+(n%base?' '+words(n%base):'')
 }
}
export function written(cents){
 const [d,f]=minor(cents).split('.')
 return ((words(Number(d))||'zero')+(d==='1'?' dollar':' dollars')+' and '+f+'/100 only').toUpperCase()
}
function paper(x,cfg,test){
 const y=['Top','Middle','Bottom'].indexOf(cfg.layout)
 const [yy,mm,dd]=x.day.split('-')
 const digits=cfg.dateStyle.replace('YYYY',yy).replace('MM',mm).replace('DD',dd)
 const field=(key,u,v,w,txt,size=11)=>{
  const pos=(ax,b)=>b+Number(cfg['shift'+ax]||0)/100+Number(cfg[key+ax]||0)/100
  const left=pos('X',u),top=pos('Y',v)
  if(left<4||left+w>212||top<4||top+9>82)throw Error('A field is outside the printable area. Reduce the layout offsets.')
  return `<span data-box="${key}" style="left:${left}mm;top:${top}mm;width:${w}mm;font-size:${size}pt">${h(txt)}</span>`
 }
 const face=field('date',151,16,53,digits,12)+field('name',27,34,123,x.payee)+field('amount',155,34,49,'**'+minor(x.amount))+
 field('words',13,47,188,written(x.amount),10)+field('memo',23,65,93,x.memo,9)
 const stub=i=>`<div class="stockStub"><div><strong>${h(S.data.book.name)}</strong><b>${x.pay?'Pay statement':'Payment advice'} · #${x.serial}</b></div>
 <div><b>${h(x.payee)}</b><b>${x.day} · ${h(S.data.book.currency)}</b></div>
 <p>${h(x.kind)} · ${h(x.ref)} · ${h(x.memo)}</p>
 ${x.pay?`<p>Employee ${h(x.pay.code)} · Hours ${minor(x.pay.regular)} regular / ${minor(x.pay.overtime)} OT / ${minor(BigInt(x.pay.sick)+BigInt(x.pay.vacation))} leave</p>
 <p>${Object.entries(x.pay.employee).filter(([,v])=>Number(v)).map(([k,v])=>h(k)+' '+cash(v)).join(' · ')||'No employee deductions'}</p>
 <div><b>Gross ${cash(x.pay.gross)}</b><b>Deductions ${cash(x.pay.withheld)}</b><b>Net ${cash(x.amount)}</b></div>`:`<div><b>Total paid</b><b>${cash(x.amount)}</b></div>`}
 <small>${i?'Issuer copy':'Recipient copy'} · ${h(ac(x.bank).name)}</small></div>`
 let count=0
 return `<article class="stockPage ${test?'stockTest':''}">${[0,1,2].map(i=>`<div class="stockPanel">${i===y?face:stub(count++)}${(test||S.data.book.practice)?'<div class="stockVoid">VOID · SAMPLE</div>':''}</div>`).join('')}</article>`
}
function output(rows,test=false){
 const ids=rows.map(x=>x.id).join(','),cfg=layout(rows[0].bank)
 const pages=rows.map(x=>paper(x,cfg,test)).join('')
 const help=test?note('Use plain paper. Select Letter, portrait, 100% scale, no headers or footers. Compare with the preprinted stock against a light. The reference line is exactly 50 mm.')+act('chequeLayout','Adjust layout',rows[0].bank)+btn('print','Print alignment sheet','Printer','primary'):
 note('A print request is recorded. Check the physical paper. If the printer did not produce a cheque, leave the number pending. Void spoiled stock before replacing it.')+btn('finishStock','Mark printed','Check','primary',ids)+act('close','Keep pending')
 modal(test?'Alignment test · '+cfg.layout:'Inspect the printed sheets',`<div class="stockConfirm">${help}</div><div id="stockSheets">${pages}</div>`,true)
 const boxes=all('#stockSheets [data-box]')
 for(const el of boxes){
  let size=parseFloat(el.style.fontSize)
  while(size>8.0&&el.scrollWidth>el.clientWidth){size-=.25;el.style.fontSize=size+'pt'}
  if(el.scrollWidth>el.clientWidth&&el.dataset.box!=='memo'){
   $('#stockSheets').remove();$('.stockConfirm').remove()
   throw Error('The '+el.dataset.box+' field is too long for this layout. Use another payment method or compatible stock.')
  }
 }
 // Reject overlaps after applying both the per-field and whole-layout adjustments.
 const bounds=boxes.slice(0,5).map(el=>el.getBoundingClientRect())
 if(bounds.some((a,i)=>bounds.slice(i+1).some(b=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top))){
  $('#stockSheets').remove();$('.stockConfirm').remove()
  throw Error('Two printed fields overlap. Adjust the stock layout before retrying.')
 }
 if(!test){
  try{window.print()}finally{$('#stockSheets')?.remove()}
 }
}
export function chequeInput(el,p){
 if(['chequeState','issueCheques'].includes(el.dataset.action))p.ids=p.ids.split(',')
}
export function chequeDone(p,result){
 if(p.action==='issueCheques')prepare(result.ids.join(','))
 if(p.action==='chequeState'&&p.status==='Print requested')output(chosen(p.ids.join(',')))
}
export function chequeAction(a,v){
 switch(a){
 case 'chequeLayout':settings(v||bank());break
 case 'testStock':output([{payee:'Avery Sample',bank:v||bank(),ref:'TEST',serial:'000000',kind:'Alignment',amount:123456,day:'2026-12-31',memo:'Plain paper alignment'}],true);break
 case 'stockDetail':detail(v);break
 case 'reserveStock':reserve(v||sel());break
 case 'prepareStock':prepare(v||sel());break
 case 'finishStock':finish(v||sel());break
 case 'voidStock':finish(v,true);break
 default:return false
 }
 return true
}

