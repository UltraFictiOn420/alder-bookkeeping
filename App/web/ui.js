import {icons} from './icons.js'
export const $=(s,root=document)=>root.querySelector(s)
export const all=(s,root=document)=>[...root.querySelectorAll(s)]
export const S={page:'Overview',session:null,data:null,id:null,report:'Income statement',query:'',filter:'All',lesson:1,tab:'Journal',locale:'en-CA',busy:false}
export const h=v=>String(v??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]))
export const icon=(name,size=18)=>`<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${(icons[name]||icons.FileText).map(([k,attrs])=>`<${k} ${Object.entries(attrs).map(([a,v])=>`${a}="${v}"`).join(' ')}/>`).join('')}</svg>`
export const btn=(act,label,ic='',style='',val='',attrs='')=>`<button type="button" class="btn ${style}" data-act="${act}" data-val="${h(val)}" ${attrs}>${ic?icon(ic):''}${h(label)}</button>`
export const square=(a,i,t,v='')=>btn(a,'',i,'icon',v,`title="${h(t)}" aria-label="${h(t)}"`)
export const brand=()=>`<div class="brand"><img alt="" src="/mark.svg">Alder<span>Books</span></div>`
export const badge=(text,color='')=>`<span class="badge ${color}">${h(text)}</span>`
export const minor=v=>{
 const n=BigInt(v),absolute=n<0n?-n:n
 return (n<0n?'-':'')+String(absolute/100n)+'.'+String(absolute%100n).padStart(2,'0')
}
export function cash(v,currency=S.data.book.currency,symbol=true){
 const nf=new Intl.NumberFormat(S.locale,{style:'currency',currency,currencyDisplay:'narrowSymbol',minimumFractionDigits:2})
 // formatToParts receives an exact decimal string.
 return nf.formatToParts(minor(v)).filter(x=>symbol||x.type!=='currency').map(x=>x.value).join('').trim()
}
export function iso(d=new Date()){return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`}
export function date(s,year=false){return s?new Date(s+'T12:00:00').toLocaleDateString(S.locale,{month:'short',day:'numeric',year:year?'numeric':undefined}):'—'}
export const evt=type=>S.data.events.filter(e=>e.kind===type)
export const eventBy=id=>S.data.events.find(e=>e.id==id)
export const can=()=>S.data?.book.role!=='Viewer'
export const senior=()=>['Reviewer','Owner'].includes(S.data?.book.role)
export const owner=()=>S.data?.book.role==='Owner'
export const ac=code=>S.data.accounts.find(a=>a.code===code)
export const acList=fn=>S.data.accounts.filter(fn).map(a=>[a.code,a.code+' · '+a.name])
export const bankList=(card=false)=>acList(a=>a.control==='bank'||card&&a.control==='card')
export const eventList=kind=>evt(kind).map(e=>[e.id,e.ref+(e.data.name?' · '+e.data.name:'')])
export const totals=(arr,f)=>arr.reduce((v,x)=>v+BigInt(f(x)),0n)
export const opts=(items,v)=>items.map(item=>{let [k,n]=Array.isArray(item)?item:[item,item];return `<option value="${h(k)}" ${String(k)===String(v)?'selected':''}>${h(n)}</option>`}).join('')
export const select=(name,label,items,v='',extra='')=>`<label>${h(label)}<select name="${name}" required ${extra}>${opts(items,v)}</select></label>`
export const input=(name,label,v='',type='text',extra='')=>`<label>${h(label)}<input name="${name}" type="${type}" value="${h(v)}" ${extra.includes('data-opt')?'':'required'} ${extra}></label>`
export const amt=(label='Amount',n='amount',v='',optional=false)=>input(n,label,v,'text',`inputmode="decimal" placeholder="0.00" ${optional?'data-opt':''}`)
export const when=(v=iso())=>input('day','Date',v,'date')
export const note=(s,kind='')=>`<div class="notice ${kind}">${icon('Info',17)}<div>${h(s)}</div></div>`
export const empty=(text='No records yet.',ic='FileText')=>`<div class="empty">${icon(ic,25)}<span>${h(text)}</span></div>`
export const tabs=(list,current,action='tab')=>`<div class="tabs">${list.map(x=>btn(action,x,'',current===x?'on':'',x)).join('')}</div>`
export const panel=(title,body,side='',cls='')=>`<section class="panel ${cls}">${title?`<header><h2>${h(title)}</h2>${side}</header>`:''}${body}</section>`
export function table(headers,rows,none='No records in this period.',cls=''){
 return rows.length?`<div class="scroll"><table class="${cls}"><thead><tr>${headers.map(s=>`<th class="${s.startsWith('#')?'num':''}">${h(s.replace(/^#/,''))}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map((cell,i)=>`<td class="${headers[i]?.startsWith('#')?'num':''}">${cell??''}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`:empty(none)
}
export const lineLink=j=>btn('entry','J'+String(j).padStart(4,'0'),'','link',j)
export const docLink=e=>btn('document',e.ref,'','link',e.id)
export const cards=(items)=>`<div class="cards">${items.map(([action,title,desc,ic,val=''])=>`<button class="card" data-act="${action}" data-val="${h(val)}"><span class="tile">${icon(ic,22)}</span><strong>${h(title)}</strong><span>${h(desc)}</span>${icon('ArrowUpRight')}</button>`).join('')}</div>`
export function download(data,name,type){
 const a=document.createElement('a'),url=URL.createObjectURL(new Blob([data],{type}))
 a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),3000)
}
export async function api(action,args={}){
 const r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-Alder':'1'},body:JSON.stringify({book:S.id,action,...args})})
 const data=await r.json()
 if(!r.ok){if(r.status===401&&S.session?.user){location.reload()}throw new Error(data.error||'The action failed. Please check your connection.')}
 return data
}
let timer
export function toast(message){
 const el=$('#toast');el.textContent=message;el.classList.add('show');clearTimeout(timer);timer=setTimeout(()=>el.classList.remove('show'),3800)
}
export function error(e){
 const box=$('#dialog[open] .error')||$('.error')
 if(box){box.textContent=e.message;box.hidden=false;box.scrollIntoView({block:'nearest'})}else toast(e.message)
}
export function modal(title,body,wide=false){
 const el=$('#dialog')
 el.className=wide?'wide':''
 el.innerHTML=`<div class="dialoghead"><h2 id="dialogtitle">${h(title)}</h2><div class="row">${body.includes('<form data-action')?btn('tips','Field help','CircleHelp','link'):''}${square('close','X','Close')}</div></div><div class="error" role="alert" hidden></div>${body}`
 if(!el.open)el.showModal()
 el.scrollTop=0
}
export function form(action,title,fields,submit='Save',wide=false,after=''){
 modal(title,`<form data-action="${action}" data-key="${crypto.randomUUID()}"><div class="fields">${fields}</div>${after}<footer>${btn('close','Cancel','','plain')}<button class="btn primary" type="submit">${h(submit)}</button></footer></form>`,wide)
}
export const full=html=>`<div class="full">${html}</div>`
export const hidden=(key,val)=>`<input type="hidden" name="${key}" value="${h(val)}">`
export const heading=(title,text,actions='')=>`<div class="title"><div><h1>${h(title)}</h1><p>${h(text)}</p></div><div class="row">${actions}</div></div>`
export const center=()=>`<div class="intro"><div class="eyebrow">START HERE</div><h1>Choose your workspace</h1><p>Practise with fictional records or set up your own empty ledger.</p></div>${cards([['practice','Practice company','Explore a complete sample ledger, take lessons and start over whenever you like.','GraduationCap'],['moveStart','Import from Sage 50','Transfer Simply Accounting records into separate books or try an Alberta example.','Upload'],['create','New business','Choose your region, currency and fiscal year. Each client has separate books.','Building2']])}`
export const userMenu=()=>`<div class="user"><span class="avatar">${h(S.session.user.name.slice(0,2).toUpperCase())}</span><div><b>${h(S.session.user.name)}</b><small>${h(S.data?.book.role||'Local account')}</small></div>${square('logout','LogOut','Sign out')}</div>`
export function pickRange(mode){
 const d=new Date(),year=d.getFullYear(),m=d.getMonth(),fiscal=Number(S.data?.book.config.fiscal||1)-1
 S.end=iso(d)
 S.start=iso(mode==='month'?new Date(year,m,1):mode==='year'?new Date(year-(m<fiscal?1:0),fiscal,1):mode==='quarter'?new Date(year,m-m%3,1):new Date(year,m-5,1))
 S.range=mode
}
