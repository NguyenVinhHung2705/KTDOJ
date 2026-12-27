// Render authenticated pages with isolated test data. All admin writes are intercepted.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { inflateSync } from 'node:zlib'
import { mkdtemp } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { chromium } from 'playwright-core'

const origin='http://127.0.0.1:8080'
const raw=execFileSync('docker',['compose','run','--rm','--no-deps','-T','-e','KTDOJ_UI_FIXTURES=1','backend',
  'python','manage.py','test','tests.test_admin_ui.AdminInterfaceTests.test_admin_pages','--noinput'],
  {encoding:'utf8',maxBuffer:8*1024*1024,windowsHide:true})
const fixtures=JSON.parse(inflateSync(Buffer.from(raw.match(/KTDOJ_FIXTURES=([A-Za-z0-9+/=]+)/)[1],'base64')).toString())
const data=fixtures['/api/manage/']
data.runs=[{state:'D',count:10}]
data.log=[{actor__username:'manager',action:'Nhập nháp Polygon',target:'sum0',created:new Date().toISOString()}]
const screenshots=process.argv.includes('--screenshots')?await mkdtemp(join(tmpdir(),'ktdoj-manage-')):null
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
try {
  const page=await browser.newPage({viewport:{width:1366,height:800}})
  page.setDefaultTimeout(6000)
  const issues=[]
  page.on('pageerror',error=>issues.push(error.message))
  page.on('response',r=>{if(r.status()>=400)issues.push(r.url()+' '+r.status())})
  const screen=async (width,name)=>{
    await page.setViewportSize({width,height:800})
    await page.evaluate(()=>document.fonts.ready)
    const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1?
      Array.from(document.querySelectorAll('body *')).filter(el=>el.getBoundingClientRect().right>innerWidth+1)
        .slice(0,6).map(el=>[el.id||el.className||el.tagName,el.scrollWidth]):null)
    if(overflow)issues.push([page.url(),width,overflow])
    const clipped=await page.evaluate(()=>Array.from(document.querySelectorAll('.form-row,.changelist-form-container,.mg-panel'))
      .filter(el=>el.scrollWidth>el.clientWidth+2).map(el=>[el.className,el.scrollWidth-el.clientWidth]))
    if(clipped.length)issues.push([page.url(),width,clipped])
    if(screenshots&&name)await page.screenshot({path:join(screenshots,name+'.png')})
  }
  if(screenshots)console.log(screenshots)
  if(process.argv.includes('--local-css')){
    await page.route('**/kt_admin/admin*.css',route=>route.fulfill({path:'backend/apps/administration/static/kt_admin/admin.css'}))
  }
  const sizes=async name=>{
    for(const width of [1366,1025,1024,960,768,390,320])await screen(width,width===1366?name:width===390?name+'-mobile':null)
    await page.setViewportSize({width:1366,height:800})
  }
  const user={id:1,username:'manager',staff:true,admin:true}
  const requests=[]
  await page.context().addCookies([{name:'csrftoken',value:'a'.repeat(32),url:origin}])
  await page.route(origin+'/api/**',route=>{
    const path=new URL(route.request().url()).pathname
    if(path==='/api/manage/polygon/'){
      const body=route.request().postDataBuffer().toString()
      const confirm=body.includes('name="confirm"')
      requests.push(confirm)
      return route.fulfill({json:confirm?{id:12}:{title:'Tổng hai số',count:1,tests:[{batch:'1',weight:100,sample:true}]}})
    }
    const responses={'/api/session/':{user},'/api/manage/':data,'/api/judge/':{online:true,queued:0,busy:1}}
    return route.fulfill({json:responses[path]||{}})
  })
  await page.route(origin+'/admin/**',route=>{
    const {pathname,search}=new URL(route.request().url())
    if(pathname==='/admin/login/'&&route.request().method()==='GET')return route.continue()
    const html=fixtures[pathname+search]
    if(!html||route.request().method()!=='GET')return route.fulfill({status:404})
    return route.fulfill({contentType:pathname==='/admin/jsi18n/'?'application/javascript':'text/html; charset=utf-8',body:html})
  })
  await page.goto(origin+'/#/manage')
  await page.locator('.mg-dot.online').waitFor()
  await sizes('dashboard')
  await page.keyboard.press('/')
  const search=page.locator('.mg-search input')
  assert.ok(await search.evaluate(el=>el===document.activeElement))
  await search.fill('doi thi')
  assert.equal(await page.locator('.mg-item').count(),1)
  await search.fill('zzzzzz')
  await page.getByText('Xóa tìm kiếm').click()
  await page.getByRole('button',{name:'Gói Polygon'}).click()
  await page.locator('[name=file]').setInputFiles({name:'sum.zip',mimeType:'application/zip',buffer:Buffer.from('test')})
  await page.locator('[name=code]').fill('sum')
  await page.locator('[name=source]').fill('KTDOJ')
  await page.getByText('Kiểm tra gói').click()
  await page.locator('.mg-preview').waitFor()
  await sizes('polygon')
  await page.locator('[name=code]').fill('sum2')
  await page.getByText('Kiểm tra gói').click()
  await page.getByText('Xác nhận nhập nháp').click()
  await page.getByText('Hoàn thiện đề bài').waitFor()
  assert.deepEqual(requests,[false,false,true])
  await page.goto(origin+'/admin/')
  await sizes('index')
  await page.locator('#kt-filter').fill('bai tap va test')
  assert.equal(await page.locator('.kt-section tbody tr:visible').count(),1)
  await page.keyboard.press('Enter')
  await page.waitForURL(origin+'/admin/problems/problem/')
  await sizes('list')
  await page.setViewportSize({width:390,height:800})
  await page.locator('.kt-filter-toggle').click()
  await page.locator('#changelist-filter details').first().waitFor()
  await page.setViewportSize({width:1366,height:800})
  await page.locator('#nav-filter').fill('doi thi')
  assert.equal(await page.locator('.kt-section tbody tr:visible').count(),1)
  for(const [path,name] of [
    ['problems/problem/add/','form'],['contests/contest/add/','contest'],['auth/user/','users'],
    [Object.keys(fixtures).find(url=>url.startsWith('/admin/auth/user/')&&url.endsWith('/change/')).slice(7),'edit-user'],
    ['login/','login'],
  ]){
    await page.goto(origin+'/admin/'+path)
    await sizes(name)
    if(name==='form'){
      assert.ok(await page.locator('.kt-jump a').evaluateAll(links=>links.length>1&&links.every(a=>document.querySelector(a.hash))))
      await page.locator('.kt-jump a').last().click()
      await page.evaluate(()=>document.documentElement.dataset.theme='dark')
      await screen(1366,'dark')
    }
    if(name==='contest'){
      await page.locator('.kt-jump a').last().click()
      await page.locator('details[open] #id_cancellation_reason').waitFor()
    }
  }
  user.staff=false
  await page.goto(origin+'/#/manage')
  await page.getByText('Cần quyền quản trị để mở trang này.').waitFor()
  assert.deepEqual(issues,[])
  console.log('Admin navigation, layouts, search, forms and Polygon preview passed.')
} finally {await browser.close()}
