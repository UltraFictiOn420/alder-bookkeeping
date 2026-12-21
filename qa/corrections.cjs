const {chromium}=require('playwright'),assert=require('node:assert/strict')
const cfg=JSON.parse(require('fs').readFileSync(0,'utf8'))
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 const p=await browser.newPage({viewport:{width:1360,height:1050}}),errors=[]
 p.setDefaultTimeout(14000)
 p.on('pageerror',e=>errors.push(e.message))
 const f=k=>p.locator('dialog[open] [name="'+k+'"]').first()
 const click=(a,v='',prefix='')=>p.locator(prefix+'[data-act="'+a+'"]'+(v?'[data-val="'+v+'"]':'')).first().click()
 const go=t=>click('go',t,'aside ')
 const submit=()=>p.locator('dialog[open] form button[type=submit]').click()
 const close=()=>p.locator('dialog[open]').waitFor({state:'hidden'})
 const confirm=async()=>{await submit();await click('commit');await close()}
 try{
  await p.goto(cfg.url)
  await p.locator('[name=name]').fill('tester')
  await p.locator('[name=password]').fill(cfg.secret)
  await p.locator('[name=password]').press('Enter')
  await go('Banking');await click('swapMatches')
  await f('second').selectOption({index:2})
  await f('reason').fill('Checked two source movements')
  await p.locator('dialog input[type=checkbox]').check()
  await submit();await close()
  console.log('PASS correct links')
  await go('Sales');await click('document',cfg.a);await click('adjustTrade');await click('movePayment')
  await f('reason').fill('Correct invoice');await submit();await close()
  console.log('PASS move receipt')
  for(const [page,id] of [['Sales',cfg.b],['Purchases',cfg.bill]]){
   await go(page);await click('document',id);await click('credit','','dialog ')
   await f('ref').fill('CR'+id);await f('amount').fill('25');await f('memo').fill('Price correction')
   await confirm()
  }
  await click('document',cfg.bill);await click('adjustTrade');await click('useCredit')
  await f('ref').fill('REFUND1');await f('reason').fill('Bank refund')
  await confirm()
  console.log('PASS partial credit and supplier refund')
  await click('switch');await click('choose',cfg.studio)
  const banner=p.locator('.trainIntro').first()
  await banner.filter({hasText:'10 shifts'}).waitFor()
  for(const count of [4,1]){
   await click('payRun','','.trainIntro ')
   await p.locator('.readyPay').first().waitFor()
   assert.equal(await p.locator('.readyPay').count(),count)
   if(count===1)assert.match(await p.locator('.payTotal').innerText(),/2,199\.50/)
   await f('verified').check();await submit();await click('commit')
   await p.locator('dialog [data-act=stub]').first().waitFor()
   await click('close','','dialog ');await close()
  }
  await banner.filter({hasText:'Team paid through'}).waitFor()
  assert.deepEqual(errors,[])
 }catch(e){
  console.error(errors,await p.locator('main h1,dialog h2,dialog .error:visible,.trainIntro').allTextContents(),await p.locator('dialog button:visible').allTextContents())
  throw e
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
