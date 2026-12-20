import { $,all,S,h,icon,btn,square,brand,badge,minor,cash,iso,date,evt,eventBy,can,senior,owner,ac,acList,bankList,eventList,totals,opts,select,input,amt,when,note,empty,tabs,panel,table,lineLink,docLink,cards,download,api,toast,error,modal,form,full,hidden,heading,center,userMenu,pickRange } from './ui.js'

export async function saveIdentity(){
 const x=await api('identityRecord')
 download(JSON.stringify(x),'Alder-comparison-'+x.file.slice(0,8)+'-'+x.book+'-'+iso()+'.json','application/json')
 toast('Comparison record exported. Keep it private. It cannot restore a backup.')
}
export async function compareIdentity(){
 const here=await api('identityRecord')
 modal('Compare company copies',note('Export a comparison record in Settings on the other copy first. This reads record identifiers locally. Keep both copies until you verify which one to use.')+
  '<label>Comparison record from the other copy<input type="file" id="comparison" accept=".json"></label><div id="compared"></div>',true)
 $('#comparison').onchange=async e=>{
  const f=e.target.files[0]
  if(!f)return
  try{
   const area=$('#compared');area.innerHTML=''
   if(f.size>32*1024*1024)throw Error('This comparison file exceeds 32 MiB.')
   const x=JSON.parse(await f.text())
   if(x.format!==here.format||x.file!==here.file||x.book!==here.book)throw Error('Different company or file identity. Compare two descendants of the same upgraded company.')
   if(!x.entries||typeof x.entries!=='object'||!Object.keys(x.entries).length||Object.entries(x.entries).some(([k,v])=>!(/^[JEMAB]\d+$/.test(k)&&typeof v==='string'&&/^[0-9a-f]{64}$/.test(v))))throw Error('Invalid record list.')
   const keys=new Set([...Object.keys(here.entries),...Object.keys(x.entries)])
   const changes=[...keys].filter(k=>x.entries[k]!==here.entries[k]).map(k=>[k,!x.entries[k]?'Only here':!here.entries[k]?'Only there':'Different contents'])
   const both=changes.some(x=>x[1]==='Different contents')||changes.some(x=>x[1]==='Only here')&&changes.some(x=>x[1]==='Only there')
   area.innerHTML='<h3>'+(!changes.length?'Compared records agree':both?'The two copies diverge':'The copies have different histories')+'</h3>'+note(changes.length+' differences. J indicates journal, E event, A account, M match and B company settings. Drafts and sign-ins are outside this comparison. No file was changed.')+
    (changes.length?table(['ID','Result'],changes.slice(0,100))+btn('exportDifferences','Export all differences','Download','outline'):'')
   const button=$('[data-act=exportDifferences]')
   if(button)button.onclick=e=>{e.stopPropagation();download('ID,Result\r\n'+changes.map(row=>row.join(',')).join('\r\n'),'Alder-differences.csv','text/csv')}
  }catch(err){error(err)}
 }
}

