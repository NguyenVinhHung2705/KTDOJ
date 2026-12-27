// Browser checks for the problem toolbar. Do not submit or change any live accounts.
import assert from 'node:assert/strict'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { chromium } from 'playwright-core'

const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
const page=await browser.newPage({viewport:{width:1440,height:860}})
const base='http://127.0.0.1:8080/#/problem/'
const account={id:82,username:'long-user-name-for-testing',permissions:[]}
const languages={CPP17:'C++17',PY3:'Python 3'}
let user=account, online=2
const beats=[],errors=[],submits=[]
const btn=name=>page.getByRole('button',{name,exact:true})
const click=name=>btn(name).click()
const time=page.locator('.sc-toggle time')
const presence=page.locator('.sd-presence')
const mount=async path=>{
  await page.goto(base+path)
  await page.locator('.sd-board').waitFor()
}
const shot=async label=>{
  if(process.argv.includes('--screenshots'))await page.screenshot({path:join(tmpdir(),'kt-challenge-'+label+'.png')})
}
page.setDefaultTimeout(5500)
page.on('pageerror',e=>errors.push(e.message))
await page.route('**/api/**',route=>{
  const req=route.request(),url=new URL(req.url()),path=url.pathname
  const send=json=>route.fulfill({json})
  if(path==='/api/session/')return send({user})
  if(path==='/api/session/presence/')return send({ok:true})
  if(path==='/api/status/')return send({online:true,queued:0,busy:0,languages})
  if(path==='/api/problems/')return send({items:[{code:'aplusb',ac:32},{code:'next',ac:20}]})
  if(path.endsWith('/presence/')){
    beats.push([path,url.search,req.method(),req.postDataJSON()?.user])
    return send({count:online})
  }
  if(path==='/api/submit/')submits.push(req.method())
  if(/^\/api\/problems\/(aplusb|next)\/$/.test(path)){
    const code=path.split('/')[3],entry=Number(url.searchParams.get('entry'))
    const exam=entry?{id:22,entry,title:'Kỳ thi thử lập trình 2026',maximum:1,format:'ICPC',
      deadline:new Date(Date.now()+3600000).toISOString()}:null
    return send({code,title:code==='next'?'Bài khác':'Tổng hai số',languages,lists:[],
      statement:'Cho hai số nguyên $a$ và $b$. Hãy tính tổng của hai số đó.',
      input:'Một dòng chứa hai số nguyên $a$ và $b$ cách nhau bởi một khoảng trắng.',
      output:'In ra một số nguyên duy nhất là tổng $a + b$.',hint:'Cộng hai số.',solution:'Dùng phép cộng.',
      topic:'Nhập môn',points:10,difficulty:'Dễ',memory:256,seconds:1,samples:[{input:'2 3\n',output:'5\n'}],
      version:1,locked:!!exam,now:new Date().toISOString(),sessions:exam?[exam]:[],exam})
  }
  return send({items:[]})
})
async function fit(width){
  await page.setViewportSize({width,height:width>=800?860:760})
  await page.waitForFunction(single=>document.querySelectorAll('.sd-panel:not([hidden])').length===(single?1:3),width<800)
  const issues=await page.evaluate(()=>{
    const problems=[]
    if(document.documentElement.scrollWidth>innerWidth)problems.push('overflow')
    const elements=[...document.querySelectorAll('.solve-header :is(.sd-actions button,.sd-title a,.sd-jump button,.sd-extras button,.tools-row button,.brand)')]
      .filter(el=>el.getClientRects().length)
    elements.forEach((el,i)=>{
      const r=el.getBoundingClientRect()
      if(r.left<0||r.right>innerWidth+1)problems.push('outside '+el.outerHTML.slice(0,80))
      for(const other of elements.slice(i+1)){
        const s=other.getBoundingClientRect()
        if(r.left<s.right-1&&r.right>s.left+1&&r.top<s.bottom-1&&r.bottom>s.top+1)
          problems.push('overlap '+el.outerHTML.slice(0,65)+' '+other.outerHTML.slice(0,65))
      }
    })
    return problems
  })
  assert.deepEqual(issues,[],width+'px '+issues.join(', '))
}
try{
  await mount('aplusb')
  await page.getByText('2 đang làm').waitFor()
  assert.deepEqual(beats.at(-1),['/api/problems/aplusb/presence/','','POST',account.id])
  await page.locator('.sd-code .cm-content').waitFor()
  await shot(1440)
  await click('Đồng hồ cá nhân')
  await shot('modes')
  await click('Bắt đầu bấm giờ')
  await page.waitForFunction(()=>document.querySelector('.sc-toggle time').textContent!=='00:00:00')
  await click('Tạm dừng đồng hồ')
  const paused=await time.innerText()
  await page.reload()
  assert.equal(await time.innerText(),paused)
  await page.getByText('2 đang làm').waitFor()
  online=3
  await click('Tiếp tục đồng hồ')
  await page.waitForFunction(before=>document.querySelector('.sc-toggle time').textContent!==before,paused)
  await page.getByText('3 đang làm').waitFor({timeout:10000})
  for(const w of [1366,1101,1024,881,800,768,640,601,600,390,320]){
    if([390,320].includes(w)){await page.setViewportSize({width:w,height:760});await shot(w)}
    await fit(w)
  }
  await click('Đồng hồ cá nhân')
  await click('Timer')
  await click('5 phút')
  const minutes=page.getByLabel('Phút',{exact:true}),seconds=page.getByLabel('Giây',{exact:true})
  assert.equal(await minutes.inputValue(),'05')
  await shot('timer')
  const box=await page.locator('.sc-menu').boundingBox()
  assert.ok(box.x>=0&&box.x+box.width<=320)
  await minutes.fill('00')
  assert.ok(await btn('Bắt đầu đếm ngược').isDisabled())
  await seconds.fill('60')
  assert.ok(await btn('Bắt đầu đếm ngược').isDisabled())
  await seconds.fill('02')
  await click('Bắt đầu đếm ngược')
  await page.reload()
  await page.getByText('Hết giờ thử thách').waitFor()
  assert.equal(await time.innerText(),'00:00:00')
  assert.deepEqual(submits,[])
  await click('Đóng thông báo hết giờ')
  assert.equal(await time.innerText(),'00:00:02')
  await fit(1440)
  await click('Bài tiếp theo')
  await page.getByRole('heading',{name:'Bài khác'}).waitFor()
  assert.equal(await time.innerText(),'00:00:00')
  await click('Bài trước')
  await page.getByRole('heading',{name:'Tổng hai số'}).waitFor()
  assert.equal(await time.innerText(),'00:00:02')
  await mount('aplusb/123')
  await page.locator('.sd-session-bar').waitFor()
  await page.getByText('3 đang làm').waitFor()
  assert.equal(beats.at(-1)[1],'?entry=123')
  assert.equal(await time.innerText(),'00:00:00')
  await click('Đồng hồ cá nhân')
  await click('Bắt đầu bấm giờ')
  await fit(800)
  await fit(320)
  await shot('exam')
  user=null
  await mount('next')
  await page.reload()
  await presence.getByText('3 đang làm').waitFor()
  assert.equal(beats.at(-1)[2],'GET')
  await click('Đồng hồ cá nhân')
  await click('Bắt đầu bấm giờ')
  await shot('guest')
  await click('Tạm dừng đồng hồ')
  await fit(320)
  await click('Tiếp tục đồng hồ')
  for(const w of [320,390,601,800,1366])await fit(w)
  await click('Đặt lại đồng hồ')
  await click('Đồng hồ cá nhân')
  await page.keyboard.press('Escape')
  await page.locator('.sc-menu').waitFor({state:'hidden'})
  assert.deepEqual(errors,[])
  console.log('Challenge clock, presence, navigation and responsive toolbar OK')
}finally{await browser.close()}
