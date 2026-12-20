const {chromium}=require('playwright')
const cfg=JSON.parse(require('node:fs').readFileSync(0,'utf8'))
const assert=require('node:assert/strict')
;(async()=>{
 assert.match(cfg.url,/^http:\/\/127\.0\.0\.1:\d+\/$/)
 const b=await chromium.launch({headless:true,channel:'chrome'})
 const p=await b.newPage({viewport:{width:1360,height:900}})
 p.setDefaultTimeout(6000)
 const errors=[]
 p.on('pageerror',e=>{errors.push(e.message);console.error('JS',e.message)})
 const one=s=>p.locator(s).first(),see=s=>one(s).waitFor(),f=k=>one('dialog[open] [name="'+k+'"]')
 const a=(act,v,root='')=>one(root+' [data-act="'+act+'"]'+(v?'[data-val="'+v+'"]':'')).click()
 const go=v=>a('go',v,'aside'),close=()=>a('close',null,'dialog'),wait=()=>one('dialog[open]').waitFor({state:'hidden'})
 const submit=()=>one('dialog[open] form:not([hidden]) button[type=submit]').click()
 async function review(year=false){
  await go('Review')
  await a(year?'yearclose':'lock')
  await f('day').fill(year?'2025-12-31':'2025-03-31')
  await submit()
  await see('dialog .cutStats')
 }
 async function counts(time,bank){
  assert.deepEqual((await p.locator('dialog .cutStats b').allTextContents()).slice(0,2),[String(time),String(bank)])
  assert.equal(await p.locator('dialog [name=confirm]').count(),time||bank?0:1)
 }
 try{
  await p.goto(cfg.url)
  await one('[name=name]').fill('tester');await one('[name=password]').fill(cfg.secret)
  await one('form[data-action=login] button[type=submit]').click()
  await see('aside nav')
  await go('Sales');await a('period')
  await f('start').fill('2025-03-01');await f('end').fill('2025-03-31');await submit();await wait()
  const row=p.locator('main tr').filter({hasText:'HISTORY'}).first()
  assert.match(await row.innerText(),/60\.00/)
  assert.equal(await row.locator('[data-act=settle]').count(),0)
  await row.locator('[data-act=laterActivity]').click()
  assert.match(await one('dialog').innerText(),/LATER/)
  assert.match(await one('dialog').innerText(),/Apr.*2.*2025|2 Apr.*2025|2025-04-02/)
  await a('document',null,'dialog')
  assert.match(await one('.docSheet .dueLine').innerText(),/60\.00/)
  assert.equal(await p.locator('dialog [data-act=settle]').count(),0)
  await p.pdf({path:cfg.pdf,format:'Letter',preferCSSPageSize:true})
  await close()
  if(!cfg.legacy){
   await go('Purchases');await a('issue','Bill')
   await f('contact').selectOption(String(cfg.supplier))
   for(const [k,v] of Object.entries({ref:'001',memo:'Possible duplicate',amount:'30',evidence:'Fixture'}))await f(k).fill(v)
   await f('tax').selectOption('Outside scope')
   await submit()
   assert.match(await one('#billConflict').innerText(),/Tool Shed/)
   await a('openBill',null,'dialog')
   assert.match(await one('.docSheet').innerText(),/Tool Shed/)
   await close();await see('[data-act=resumeWork]')
   await go('Employees');await a('profile',cfg.emp);await a('personTab',cfg.emp+'|Time & leave')
   await a('advanceLeave',null,'dialog')
   await f('note').fill('Authorized by reviewed time card')
   await f('day').fill('2025-03-15');await f('hours').fill('8');await f('confirmed').check()
   await submit()
   await see('dialog [data-act=personTab]')
   assert.match(await one('dialog').innerText(),/Authorized by reviewed time card/)
   await close()
   await review(true);await counts(1,1);await close()
   await review();await counts(1,1);await a('timeDecision',null,'dialog')
  }else{
   await go('Employees');await a('tab','Timesheets');await a('recoverTime')
   await f('note').fill('Verified against prior approved shift card')
   await f('confirmed').check()
  }
  await f('decision').selectOption('Approved');await submit();await wait()
  if(!cfg.legacy){
   await review();await counts(0,1);await a('goBank',null,'dialog')
  }else{
   await go('Banking');await a('toggleRecovery')
  }
  const form=one('form[data-action='+(cfg.legacy?'recoverBank':'reconcile')+']')
  const match=form.locator('[data-match="'+cfg.row+'"]')
  await match.selectOption(String(cfg.line))
  await form.locator('[name=day]').fill('2025-03-31')
  await form.locator('[name=ending]').fill('100')
  if(cfg.legacy){
   await form.locator('[name=reason]').fill('Verified using original statement and journal')
   await form.locator('[name=confirmed]').check()
  }
  await form.locator('button.primary').click()
  await match.waitFor({state:'detached'})
  if(!cfg.legacy){
   await review();await counts(0,0);await f('confirm').fill('LOCK');await submit();await wait()
  }else await go('Review')
  await p.getByText('Locked through 2025-03-31',{exact:true}).first().waitFor()
  assert.deepEqual(errors,[])
 }catch(e){
  console.error((await p.locator('dialog[open], main h1,.toast,.error:visible').allInnerTexts()).join(' ').slice(-850))
  throw e
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

