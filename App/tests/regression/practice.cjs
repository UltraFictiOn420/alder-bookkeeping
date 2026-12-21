const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const cfg=JSON.parse(fs.readFileSync(0,'utf8'))
;(async()=>{
 const b=await chromium.launch({headless:true,channel:'chrome'})
 const p=await b.newPage({viewport:{width:1400,height:1000}}),errors=[]
 const ui=s=>p.locator(s).first()
 const click=(a,v='',prefix='')=>ui(prefix+'[data-act="'+a+'"]'+(v?'[data-val="'+v+'"]':'')).click()
 const f=k=>ui('dialog[open] [name="'+k+'"]')
 const go=t=>click('go',t,'aside ')
 const submit=()=>ui('dialog form button[type=submit]').click()
 const see=sel=>ui(sel).waitFor()
 const close=()=>p.locator('dialog[open]').waitFor({state:'hidden'})
 const shot=async name=>{
  if(process.env.PRACTICE_SHOTS)await p.screenshot({path:path.join(process.env.PRACTICE_SHOTS,name+'.png')})
 }
 p.on('pageerror',e=>errors.push(e.message))
 p.setDefaultTimeout(18000)
 async function payroll(first){
   await click('payRun','','.trainIntro ')
   await see('.payTotal')
   assert.equal(await p.locator('.readyPay input:checked').count(),5)
   assert.ok(await f('ref').inputValue())
   assert.equal(await p.locator('.readyPay [name=employee_Benefits]').count(),5)
   assert.ok((await p.locator('.readyPay [name=employee_Benefits]').evaluateAll(es=>es.every(x=>Number(x.value)>0))))
   const txt=await ui('.payTotal').innerText()
   if(first){
    await shot('register')
    await ui('.readyPay summary').click()
    await see('dialog [name=employee_Benefits]')
    await ui('.readyPay summary').click()
    await ui('.readyPay label input[type=checkbox]').uncheck()
    assert.notEqual(await ui('.payTotal').innerText(),txt)
    await ui('.readyPay label input[type=checkbox]').check()
    assert.equal(await ui('.payTotal').innerText(),txt)
   }
   await f('verified').check();await submit();await see('#confirm')
   assert.equal(await p.locator('#confirm > details').count(),5)
   const amounts=await p.locator('.payTotal strong').allTextContents()
   for(const amount of amounts.slice(1))assert.ok((await ui('#confirm').innerText()).includes(amount.trim()),amount)
   if(first)await shot('preview')
   await click('commit');await see('dialog [data-act=stub]')
   assert.equal(await p.locator('dialog [data-act=stub]').count(),5)
   await click('stub','','dialog ');await see('text=YTD through pay date')
   await click('close','','dialog ');await close()
 }
 try{
  await p.goto(cfg.url);await ui('[name=name]').fill('practice.test')
  for(const k of ['password','repeat'])await ui('[name='+k+']').fill(cfg.secret)
  await ui('form button[type=submit],form button:not([type])').click()
  for(const [i,k] of cfg.companies.entries()){
   if(i){await click('switch');await click('practice','','dialog ')}else await click('practice')
   await f('scenario').selectOption(k);await submit();await close();await see('.trainIntro')
   if(!i){
    await shot('dashboard')
    await go('Practice');await see('.exerciseDesk');await shot('desk')
    assert.equal(await p.locator('.deskItem').count(),21)
    assert.equal(await ui('[data-task-count]').textContent(),'21 tasks')
    await p.setViewportSize({width:390,height:844})
    await shot('desk-compact')
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1))
    await p.setViewportSize({width:1400,height:1000})
   }
   await go('Payroll')
   assert.equal(await p.locator('main [data-act=batch]').count(),12)
   await payroll(i===0)
   if(!i||cfg.all){
    await click('timeDecision','','.trainIntro ');await f('decision').selectOption('Approved');await submit();await close()
    await go('Payroll');await click('nextPeriod');await f('confirm').check();await submit();await close()
    await payroll(false)
    for(const label of ['Receive payment','Pay bill']){
      await go('Practice')
      const group=p.locator('.deskGroup').nth(1)
      if(!(await group.evaluate(n=>n.open)))await group.locator('summary').click()
      await group.getByRole('button',{name:label,exact:true}).click()
      await see('dialog [name=amount]')
      assert.ok(Number(await f('amount').inputValue())>0)
      await submit();await see('#confirm');await click('commit');await close()
    }
    await go('Practice')
    const group=p.locator('.deskGroup').nth(1)
    if(!(await group.evaluate(n=>n.open)))await group.locator('summary').click()
    await group.getByRole('button',{name:'Resume draft'}).click()
    assert.ok((await f('ref').inputValue()).endsWith('-DRAFT1'))
    await submit();await see('#confirm');await click('commit');await close()
    await go('Practice')
    const list=await p.locator('#sampleEntry option').evaluateAll(opts=>opts.map(x=>x.value))
    assert.equal(list.length,14)
    for(const key of list){
      console.log('Exercise',k,key)
      await go('Practice')
      await ui('#sampleEntry').selectOption(key)
      await click('exampleEntry')
      await see('dialog [name=day],dialog [name=csv]')
      assert.deepEqual(await p.locator('dialog :invalid').evaluateAll(ns=>ns.map(x=>[x.tagName,x.name])),[])
      await submit()
      if(key!=='budget'){await see('#confirm');await click('commit')}
      await close()
    }
    console.log('PASS 14 prefilled exercises through posting or save')
    console.log('PASS second prepared payroll, time approval, receipt, supplier payment and resumed invoice')
   }
   console.log('PASS payroll, preview and stubs',k)
  }
  assert.deepEqual(errors,[])
 }catch(e){
  console.error(errors)
  console.error((await p.locator('dialog[open],main h1,.toast,.error:visible').allInnerTexts()).join(' ').slice(-640))
  await shot('failure')
  throw e
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

