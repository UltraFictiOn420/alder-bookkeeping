const {chromium}=require('playwright'),assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path'),cfg=JSON.parse(fs.readFileSync(0,'utf8'))
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true})
 const p=await b.newPage({viewport:{width:1370,height:950}}),errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.setDefaultTimeout(20000)
  p.on('console',msg=>{if(msg.type()==='error')console.error('Browser',msg.text().slice(0,200))})
  p.on('response',r=>{if(r.status()>=400)console.error('HTTP',r.status(),r.url())})
  p.on('requestfailed',r=>console.error('Failed request',r.url(),r.failure()?.errorText))
 const ui=s=>p.locator(s).first(),click=(a,v='')=>ui('[data-act="'+a+'"]'+(v?'[data-val="'+v+'"]':'')).click()
 const see=s=>ui(s).waitFor(),f=k=>ui('dialog[open] [name="'+k+'"]')
 const submit=()=>ui('dialog form button[type=submit]').click()
 const shot=async name=>{if(process.env.ALDERSHOTS)await p.screenshot({path:path.join(process.env.ALDERSHOTS,name+'.png')})}
 try{
  await p.goto(cfg.url)
  await p.locator('[name=name]').first().waitFor().catch(async e=>{
   console.error('Startup',errors,await p.locator('body').innerText(),await p.evaluate(()=>performance.getEntriesByType('resource').map(r=>[r.name,r.duration])))
   throw e
  })
  await ui('[name=name]').fill('transfer.test')
  for(const k of ['password','repeat'])await ui('[name='+k+']').fill(cfg.secret)
  await ui('form button[type=submit],form button:not([type])').click()
  await click('moveStart');await see('#moveFiles');await shot('source')
  await ui('#moveFiles').setInputFiles({name:'contacts.csv',mimeType:'text/csv',buffer:Buffer.from('20001,1,Customers\nCafé Central,Julien\n','latin1')})
  await see('.moveToken')
  await f('name').fill('Contact trial')
  await submit();await see('#moveMap');await submit()
  await see('#moveVerify');await ui('#moveVerify input').check();await submit()
  await ui('#moveUndo').waitFor({state:'attached'})
  await ui('#moveUndo').evaluate(n=>n.closest('details').open=true)
  await f('confirm').fill('UNDO');await submit();await see('[data-act=moveStart]')
  await click('moveStart');await click('moveExample')
  await see('#moveMap');await shot('match')
  assert.equal(await p.locator('[data-source]').count(),9)
  await submit();await see('#moveVerify');await shot('verify')
  assert.match(await ui('dialog').innerText(),/9,070\.00/)
  await ui('#moveVerify input').check();await submit()
  await see('#moveQuery')
  await ui('#moveQuery').fill('winter overhaul')
  await see('#moveRecords tbody')
  assert.equal(await p.locator('#moveRecords tbody tr').count(),2)
  const down=p.waitForEvent('download')
  await click('moveSave')
  const download=await down
  assert.match(fs.readFileSync(await download.path(),'utf8'),/Willow Rim Cycles/)
  await click('moveFinish')
  await see('[data-act=moveReport]')
  await click('go','Employees');await see('text=Mira Singh')
  await click('go','Accounting');await click('journal')
  await f('memo').fill('First click')
  for(const [i,code] of ['1000','4100'].entries())await p.locator('.jline [data-code]').nth(i).selectOption(code)
  await ui('.jline [data-debit]').fill('111.27')
  const amount=p.locator('.jline [data-credit]').nth(1)
  await amount.fill('111.26');await submit();await see('dialog .error:not([hidden])')
  await amount.fill('111.27');await submit();await see('#confirm');await click('commit')
  await p.locator('dialog[open]').waitFor({state:'hidden'})
  console.log('PASS file upload, undo, sample mapping, totals, source search, report download and single-click correction')
  await click('switch');await click('practice');await f('scenario').selectOption('Studio');await submit()
  await see('.trainIntro')
  await click('go','Reports');await see('#report')
  for(const kind of ['General ledger','Trial balance','Employee earnings','Tax working paper','Leave activity']){
   await ui('#report').selectOption(kind);await see('table.report')
   await p.pdf({path:path.join(cfg.folder,kind+'.pdf'),preferCSSPageSize:true})
  }
  await click('switch');await click('moveStart');await see('#moveStart')
  await p.setViewportSize({width:390,height:840})
  await shot('transfer-phone')
  for(const sel of ['#moveStart','#moveMap','#moveVerify']){
    await see(sel)
    assert.ok(await ui('dialog').evaluate(e=>e.scrollWidth<=e.clientWidth+2),sel)
    if(sel==='#moveStart'){await click('moveExample');await see('#moveMap')}
    if(sel==='#moveMap'){await click('close');break}
  }
  assert.deepEqual(errors,[])
 }catch(e){
  console.error(errors,await p.locator('.error:visible,dialog h2,main h1').allTextContents())
  await shot('failed')
  throw e
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
