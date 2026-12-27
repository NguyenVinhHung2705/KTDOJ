// Exercise publishing and filtering without touching any real posts.
import assert from 'node:assert/strict'
import { chromium } from 'playwright-core'

const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
try {
  const page=await browser.newPage()
  page.setDefaultTimeout(10000)
  const errors=[],downloads=[]
  page.on('pageerror',e=>errors.push(e.stack||e.message))
  page.on('download',d=>downloads.push(d.suggestedFilename()))
  page.on('console',m=>{if(m.type()==='error')console.error(m.text())})
  await page.setContent('<h1 style="break-after:page">Page one</h1><h2>Page two</h2>')
  const pdf=await page.pdf()
  const origin='http://127.0.0.1:8080'
  const title='Đồ thị cơ bản'
  const filename='a'.repeat(150)+'.pdf'
  const teacher={id:22,username:'teacher',staff:false,permissions:[]}
  let user=teacher, published=false
  // Download navigation may be handled outside the original page by the browser.
  await page.context().route(origin+'/api/**',route=>{
    const req=route.request()
    const url=new URL(req.url())
    if(url.pathname==='/api/session/')return route.fulfill({json:{user}})
    if(url.pathname==='/api/knowledge/900001/preview/')return route.fulfill({contentType:'application/pdf',body:pdf})
    if(url.pathname==='/api/knowledge/900001/file/')return route.fulfill({
      headers:{'Content-Disposition':'attachment; filename="'+filename+'"'},body:pdf})
    if(url.pathname==='/api/knowledge/2/preview/')return route.fulfill({contentType:'text/plain',body:'Văn bản <strong>demo</strong>'})
    if(url.pathname!=='/api/knowledge/')return route.fulfill({json:{}})
    if(req.method()==='POST'){
      published=req.postDataBuffer().includes(filename)
      return route.fulfill({json:{id:1}})
    }
    const posts=published?[{id:900001,title,filename,author:teacher.username,created:new Date().toISOString(),content:'',can_delete:!!user}]:[]
    if(published)posts.push({...posts[0],id:2,filename:'demo.md'})
    return route.fulfill({json:{can_share:!!user,posts}})
  })
  await page.goto(origin+'/#/knowledge')
  const input=page.locator('[name=title]')
  await input.fill(title)
  await page.locator('[name=file]').setInputFiles({name:filename,mimeType:'application/pdf',buffer:Buffer.from('%PDF')})
  await page.getByPlaceholder('Tên bài hoặc nội dung').fill('đồ thị')
  await page.getByText('Chưa có bài chia sẻ phù hợp.').waitFor()
  assert.equal(await input.inputValue(),title,'Filtering must preserve the draft')
  await page.getByText('Đăng chia sẻ').click()
  await page.locator('.knowledge-post').first().waitFor()
  assert.equal(await input.inputValue(),'')
  assert.equal(await page.getByText('Xóa bài chia sẻ').count(),2)
  user=null
  await page.reload()
  const card=page.locator('.knowledge-post').first()
  await card.waitFor()
  assert.equal(await page.locator('.knowledge-form,.knowledge-post .link').count(),0)
  assert.equal(await card.locator('a').getAttribute('href'),'/api/knowledge/900001/file/')
  await card.locator('.knowledge-open').click()
  const dialog=page.getByRole('dialog')
  await dialog.locator('canvas[aria-label="Trang 1"]').waitFor()
  assert.ok(await dialog.locator('canvas').evaluate(c=>c.width>200&&c.height>200))
  await dialog.getByRole('button',{name:'Trang sau'}).click()
  await dialog.locator('canvas[aria-label="Trang 2"]').waitFor().catch(async error=>{
    console.log('Page navigation failed',errors,await page.locator('body').innerText())
    throw error
  })
  await dialog.getByRole('button',{name:'Phóng to'}).click()
  await dialog.getByText('125%').waitFor()
  for(const width of [320,390,768,1366]){
    await page.setViewportSize({width,height:800})
    await dialog.locator('canvas').waitFor()
    assert.ok(await dialog.evaluate(el=>el.scrollWidth<=el.clientWidth+1),'Reader overflow at '+width)
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow at '+width)
  }
  await page.keyboard.press('Escape')
  await dialog.waitFor({state:'hidden'})
  await page.locator('.knowledge-open').last().click()
  await dialog.getByText('Văn bản <strong>demo</strong>').waitFor()
  assert.equal(await dialog.locator('pre strong').count(),0)
  await dialog.getByLabel('Đóng tài liệu').click()
  assert.deepEqual(downloads,[])
  const [download]=await Promise.all([page.waitForEvent('download'),card.getByText('Tải về').click()])
  assert.equal(download.suggestedFilename(),filename)
  assert.deepEqual(errors,[])
  console.log('PASS teacher drafts, guest PDF navigation, zoom, plain text, mobile and separate download')
} finally { await browser.close() }
