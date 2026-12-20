// The desktop window owns the lifetime of the portable session.
// Stop displaying an old ledger after the local server has gone away.
let failed=0
let pending=false
let interval
async function live(){
 if(pending)return
 pending=true
 try {
  const r=await fetch('/mark.svg',{cache:'no-store',signal:typeof AbortSignal.timeout==='function'?AbortSignal.timeout(20000):undefined})
  if(!r.ok || !r.headers.get('Content-Type')?.includes('image/svg')) throw new Error()
  failed=0
 }catch{
  if(++failed>=2){
   clearInterval(interval)
   const msg=document.createElement('main')
   const head=document.createElement('h1')
   const note=document.createElement('p')
   head.textContent='Alder Portable is disconnected'
   note.textContent='Close this tab. Check the Alder Books window before ejecting the drive.'
   msg.append(head,note)
   document.title='Alder Portable'
   document.body.replaceChildren(msg)
   sessionStorage.clear()
  }
 }finally{pending=false}
}
interval=setInterval(live,4000)
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload()})

