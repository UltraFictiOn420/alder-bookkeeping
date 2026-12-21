import {$,all,S,h} from './ui.js'
import {reportData} from './pages.js'

function remove(){$('#paperReport')?.remove()}
window.addEventListener('afterprint',remove)
window.addEventListener('beforeprint',()=>{
 remove()
 if($('#dialog').open||S.page!=='Reports')return
 const r=reportData(),node=document.createElement('section')
 node.id='paperReport'
 const info=S.data.book
 const sort=S.sort==null?'Original order':r.columns[S.sort]+(S.direction===1?' ascending':' descending')
 const filter=[S.account&&'Account '+S.account,S.query&&'Search '+S.query].filter(Boolean).join(' · ')||'No filters'
 const cells=row=>'<tr>'+Array.from(row.cells,t=>'<td>'+h(t.textContent)+'</td>').join('')+'</tr>'
 const entries=all('.report tbody tr')
 const before=entries.slice(0,-4).map(cells).join(''),last=entries.slice(-4).map(cells).join('')
 node.innerHTML=`<table><thead><tr><th colspan="${r.columns.length}"><b>${h(info.name)} · ${h(S.report)}</b>
 <div>${h(S.start)} – ${h(S.end)} · ${h(info.currency)} · ${h(filter)} · ${h(sort)}</div>
 ${r.note?'<div>'+h(r.note)+'</div>':''}${S.query?'<div>Totals cover the whole report.</div>':''}</th></tr>
 <tr>${r.columns.map(x=>'<th>'+h(x)+'</th>').join('')}</tr></thead>
 <tbody>${before}</tbody><tbody class="tail">${last}</tbody></table>${entries.length?'':'<p>No matching rows.</p>'}`
 document.body.append(node)
})
const labelRegions=()=>{
 for(const box of all('.scroll:not([role])')){
  box.setAttribute('role','region')
  box.setAttribute('aria-label',box.closest('.panel')?.querySelector('h2')?.textContent||box.closest('dialog')?.querySelector('h2')?.textContent||S.page+' table')
  box.tabIndex=0
 }
}
new MutationObserver(labelRegions).observe(document.body,{subtree:true,childList:true})
labelRegions()

