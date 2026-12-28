// Read public pages, simulate outages and leave real user data untouched.
import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'

const base='http://127.0.0.1:8080/#/'
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
const errors=[]
try {
  const page=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'})
  page.setDefaultTimeout(8000)
  page.on('pageerror',e=>errors.push(e.message))
  let ready
  const session=new Promise(resolve=>{ready=resolve})
  await page.route('**/api/session/',async route=>{
    await session
    await route.fulfill({json:{user:null}})
  })
  await page.goto(base+'problems')
  await page.getByRole('status').getByText('Đang kết nối KTDOJ…').waitFor()
  ready()
  await page.locator('.problem-name').first().waitFor()
  await page.keyboard.press('Tab')
  assert.equal(await page.locator(':focus').textContent(),'Đến nội dung')
  await page.keyboard.press('Enter')
  await page.waitForSelector('main:focus')
  assert.equal(page.url(),base+'problems')
  await page.keyboard.press('/')
  await page.waitForSelector('input[aria-label="Tìm bài tập"]:focus')
  await page.getByRole('button',{name:'Bộ lọc nâng cao'}).click()
  await page.getByLabel('Từ điểm').fill('100')
  await page.getByLabel('Đến điểm').fill('1')
  assert.equal(await page.locator('input[aria-invalid=true]').count(),2)
  await page.getByRole('button',{name:'Tìm lại từ đầu'}).click()
  await page.waitForSelector('input[aria-label="Tìm bài tập"]:focus')

  await page.route('**/api/judge/',route=>route.fulfill({status:503,json:{detail:'Máy chấm tạm ngừng'}}),{times:1})
  await page.goto(base+'status')
  await page.getByRole('alert').getByRole('button',{name:'Thử lại'}).click()
  await page.locator('.judge-languages dt').first().waitFor()
  await page.locator('.topnav a[href="#/contests"]').click()
  await page.waitForSelector('main:focus')
  await page.locator('.ct-group').first().waitFor()
  await page.setViewportSize({width:320,height:720})
  const filters=page.getByRole('button',{name:/^Bộ lọc/})
  const mode=page.getByLabel('Hình thức thi')
  assert.equal(await mode.isVisible(),false)
  await filters.click()
  await mode.selectOption('team')
  await filters.click()
  assert.equal(await filters.getAttribute('aria-expanded'),'false')
  await page.getByRole('button',{name:'Xóa bộ lọc'}).click()
  assert.equal(await mode.inputValue(),'')
  await page.getByRole('button',{name:'Danh mục'}).click()
  await page.keyboard.press('End')
  assert.ok(await page.locator('#site-menu :focus').evaluate(el=>el===el.parentElement.lastElementChild))
  await page.keyboard.press('Home')
  assert.equal(await page.locator('#site-menu :focus').getAttribute('href'),'#/problems')
  await page.keyboard.press('Escape')
  await page.waitForSelector('button[aria-label="Danh mục"]:focus')
  await page.goto(base+'proposals')
  await page.locator('.access-prompt button').click()
  await page.locator('input[name=username]:focus').waitFor()
  await page.locator('.app-header a.link').click()
  await page.locator('.access-prompt h1').waitFor()
  assert.equal(page.url(),base+'proposals')
  console.log('PASS pending, skip link, error recovery, navigation, filters and return to proposals')

  for(const width of [320,390,768,1024,1920]){
    await page.setViewportSize({width,height:width>1080?1080:820})
    for(const [path,selector] of Object.entries({
      problems:'.problem-name',users:'.users-person',contests:'.ct-event',status:'.judge-languages',
      submissions:'.sb-row',rankings:'.rankings table',learn:'.learn-sample',knowledge:'.knowledge-tools',
      proposals:'.access-prompt',login:'.auth-heading','problem/aplusb':'.sd-board',
    })){
      await page.goto(base+path)
      await page.locator(selector).first().waitFor()
      await page.evaluate(()=>document.fonts.ready)
      const issues=await page.evaluate(()=>{
        const found=[]
        if(document.documentElement.scrollWidth>innerWidth+1)found.push('horizontal scroll')
        if(document.querySelectorAll('main h1').length!==1)found.push('main heading')
        for(const el of document.querySelectorAll('button,a[href],input,textarea,select')){
          if(!el.checkVisibility()||el.closest('[inert]'))continue
          const name=el.getAttribute('aria-label')||el.getAttribute('aria-labelledby')||el.title||el.labels?.length||
            (!el.matches('input,select,textarea')&&(el.innerText.trim()||el.querySelector('img[alt]')))
          if(!name)found.push(el.outerHTML.slice(0,90))
        }
        if(parseFloat(getComputedStyle(document.querySelector('button')).transitionDuration)>.001)found.push('motion')
        return found
      })
      if(issues.length)errors.push([path,width,issues])
    }
    console.log('Checked',width)
  }
  assert.deepEqual(errors,[])
} finally {await browser.close()}
