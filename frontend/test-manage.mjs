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
    if(name==='submissions'||name==='submissions-mobile'){
      const stamp=page.locator('[data-column=submitted_at]').first()
      await stamp.scrollIntoViewIfNeeded()
      assert.equal(await stamp.innerText(),'28/12/26 01:05')
      assert.equal(await stamp.evaluate(el=>el.getClientRects().length),1)
    }
    const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1?
      Array.from(document.querySelectorAll('body *')).filter(el=>el.getBoundingClientRect().right>innerWidth+1)
        .slice(0,6).map(el=>[el.id||el.className||el.tagName,el.scrollWidth]):null)
    if(overflow)issues.push([page.url(),width,overflow])
    const clipped=await page.evaluate(()=>Array.from(document.querySelectorAll('.admin-edit,.admin-grid,.mg-panel'))
      .filter(el=>el.scrollWidth>el.clientWidth+2).map(el=>[el.className,el.scrollWidth-el.clientWidth]))
    if(clipped.length)issues.push([page.url(),width,clipped])
    if(screenshots&&name)await page.screenshot({path:join(screenshots,name+'.png')})
  }
  if(screenshots)console.log(screenshots)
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
    const query=new URL(route.request().url()).search
    return route.fulfill({json:responses[path]||fixtures[path+query]||fixtures[path]||{}})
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
  await page.waitForURL('**/#/manage')
  await page.locator('.admin-rail a[href="#/manage/problems.problem"]').click()
  await page.getByRole('link',{name:'sum0'}).waitFor()
  await sizes('problems')
  await page.getByLabel('Tìm bản ghi').fill('sum2')
  await page.getByLabel('Tìm bản ghi').press('Enter')
  await page.waitForURL('**/#/manage/problems.problem?q=sum2')
  await page.getByRole('link',{name:'sum2'}).waitFor()
  assert.equal(await page.getByRole('link',{name:'sum1'}).count(),0)
  await page.getByRole('link',{name:'Thêm mới'}).click()
  await page.getByRole('button',{name:'Giới hạn và bộ test'}).click()
  assert.ok(await page.getByRole('heading',{name:'Giới hạn và bộ test'}).evaluate(el=>document.activeElement===el))
  await sizes('problem')
  await page.goto(origin+'/#/manage/contests.contest/new')
  await page.getByRole('heading',{name:'Lịch thi và đăng ký'}).waitFor()
  await sizes('contest')
  await page.goto(origin+'/admin/submissions/submission/')
  await page.locator('[data-column=submitted_at]').first().waitFor()
  await sizes('submissions')
  await page.goto(origin+'/#/manage/auth.user')
  await page.getByRole('table').getByRole('link').first().click()
  await page.getByLabel('Vai trò',{exact:true}).waitFor()
  await page.getByText('Quyền nâng cao').click()
  await sizes('account')
  await page.getByRole('tab',{name:'Mật khẩu'}).click()
  await page.getByLabel('Mật khẩu mới',{exact:false}).first().waitFor()
  await page.goto(origin+'/#/manage')
  await page.getByTitle('Thu gọn điều hướng').click()
  await page.getByTitle('Mở điều hướng').click()
  user.staff=false
  await page.reload()
  await page.goto(origin+'/#/manage')
  await page.getByText('Cần quyền quản trị để mở trang này.').waitFor()
  assert.deepEqual(issues,[])
  console.log('Admin navigation, layouts, search, forms and Polygon preview passed.')
} finally {await browser.close()}
