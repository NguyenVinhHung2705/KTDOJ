// Exercise publishing and filtering without touching any real posts.
import assert from 'node:assert/strict'
import { chromium } from 'playwright-core'
import { fileURLToPath } from 'node:url'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
try {
  const page=await browser.newPage()
  page.setDefaultTimeout(10000)
  const errors=[],downloads=[]
  page.on('pageerror',e=>errors.push(e.stack||e.message))
  page.on('download',d=>downloads.push(d.suggestedFilename()))
  page.on('console',m=>{if(m.type()==='error')console.error(m.text())})
  await page.setContent(`<style>
    @page {margin:54px} body{font:18px/1.6 Arial;color:#242832}
    h1{font-size:30px;color:#841623} h2{font-size:23px}
    pre{background:#f5f5f5;padding:22px;line-height:1.65;font-size:15px}
    aside{border-left:4px solid #9e1a23;padding-left:18px}
  </style>
  <h1>Biểu diễn đồ thị</h1>
  <p>Đồ thị gồm một tập đỉnh và các cạnh nối giữa chúng. Mỗi cách biểu diễn phù hợp với một nhóm bài toán khác nhau.</p>
  <h2>Danh sách kề</h2><p>Với mỗi đỉnh u, lưu tất cả các đỉnh v kề với u trong một danh sách.</p>
  <pre>vector&lt;vector&lt;int&gt;&gt; g(n);\nfor (auto [u, v] : edges) {\n    g[u].push_back(v);\n    g[v].push_back(u);\n}</pre>
  <h2>Ma trận kề</h2><p>Mỗi ô (u, v) cho biết có cạnh nối từ u đến v hay không.</p>
  <aside>Hãy cân nhắc số đỉnh và mật độ cạnh trước khi chọn cấu trúc dữ liệu.</aside>
  <h1 style="break-before:page">Duyệt đồ thị</h1><h2>Tìm kiếm theo chiều rộng</h2>
  <p>Dùng một hàng đợi để lần lượt thăm các đỉnh theo khoảng cách tăng dần.</p>
  <h2>Tìm kiếm theo chiều sâu</h2><p>Đi sâu nhất có thể trước khi quay lui.</p>`)
  const pdf=await page.pdf({format:'A4',tagged:true,outline:true})
  const slides=await page.pdf({format:'A4',landscape:true,outline:false})
  await page.setContent('<style>body{margin:0}section{break-after:page;height:290mm}'+
    'article{height:120mm;font:16px/26px Arial;margin:0 12mm}article+article{margin-top:40mm}</style>'+
    Array.from({length:25},(_,i)=>{
      const lines='Nội dung bài học để thử chế độ đọc lớn<br>'.repeat(16)
      if(i===12)return '<section><article>'+lines+'</article><article>'+lines+'</article></section>'
      if(i===13)return '<section><div style="border:2px solid;margin-inline:12mm;height:265mm">'+lines+'</div></section>'
      return '<section>Bài '+(i+1)+'</section>'
    }).join(''))
  const book=await page.pdf({format:'A4',outline:false})
  const origin='http://127.0.0.1:8080'
  if(process.env.KNOWLEDGE_DIST) await page.route(origin+'/**',r=>{
    const path=new URL(r.request().url()).pathname
    return path==='/'||path.startsWith('/assets/')?
      r.fulfill({path:fileURLToPath(new URL('./dist'+(path==='/'?'/index.html':path),import.meta.url))}):r.fallback()
  })
  const snap=async name=>{
    if(process.env.KNOWLEDGE_SNAP)await page.screenshot({path:join(tmpdir(),'kt-reader-'+name+'.png')})
  }
  const title='Đồ thị cơ bản'
  const filename='a'.repeat(150)+'.pdf'
  const admin={id:22,username:'admin',admin:true,staff:true,permissions:[]}
  let user=admin, published=false
  // Download navigation may be handled outside the original page by the browser.
  await page.context().route(origin+'/api/**',route=>{
    const req=route.request()
    const url=new URL(req.url())
    if(url.pathname==='/api/session/')return route.fulfill({json:{user}})
    if(url.pathname==='/api/knowledge/900001/preview/')return route.fulfill({contentType:'application/pdf',body:pdf})
    if(url.pathname==='/api/knowledge/3/preview/')return route.fulfill({contentType:'application/pdf',body:slides})
    if(url.pathname==='/api/knowledge/4/preview/')return route.fulfill({contentType:'application/pdf',body:book})
    if(url.pathname==='/api/knowledge/900001/file/')return route.fulfill({
      headers:{'Content-Disposition':'attachment; filename="'+filename+'"'},body:pdf})
    if(url.pathname==='/api/knowledge/2/preview/')return route.fulfill({contentType:'text/plain',body:'Văn bản <strong>demo</strong>'})
    if(url.pathname!=='/api/knowledge/')return route.fulfill({json:{}})
    if(req.method()==='POST'){
      published=req.postDataBuffer().includes(filename)
      return route.fulfill({json:{id:1}})
    }
    const posts=published?[{id:900001,title,filename,author:admin.username,created:new Date().toISOString(),content:'',can_delete:!!user?.admin}]:[]
    if(published&&!user)posts.push({...posts[0],id:3,filename:'slides.pdf'})
    if(published&&!user)posts.push({...posts[0],id:4,filename:'book.pdf',title:'Tài liệu học tập '.repeat(11)})
    if(published)posts.push({...posts[0],id:2,filename:'demo.md'})
    if(published&&!user)posts.push({...posts[0],id:5,filename:'',content:'Nội dung bài viết. '.repeat(80)})
    return route.fulfill({json:{can_share:!!user?.admin,posts}})
  })
  await page.goto(origin+'/#/knowledge')
  await page.getByRole('button',{name:'Chia sẻ tài liệu'}).click()
  const input=page.locator('[name=title]')
  await input.fill(title)
  await page.locator('[name=file]').setInputFiles({name:filename,mimeType:'application/pdf',buffer:Buffer.from('%PDF')})
  await page.getByRole('button',{name:'Thu gọn'}).click()
  await page.getByRole('button',{name:'Chia sẻ tài liệu'}).click()
  assert.equal(await page.locator('[name=file]').evaluate(el=>el.files[0].name),filename)
  await page.getByPlaceholder('Tên bài hoặc nội dung').fill('đồ thị')
  await page.getByText('Chưa có bài chia sẻ phù hợp.').waitFor()
  assert.equal(await input.inputValue(),title,'Filtering must preserve the draft')
  await page.getByText('Đăng chia sẻ').click()
  await page.locator('.knowledge-post').first().waitFor()
  assert.equal(await input.inputValue(),'')
  assert.equal(await page.getByText('Xóa bài chia sẻ').count(),2)
  user={id:23,username:'reader',admin:false,staff:false,permissions:[]}
  await page.reload()
  await page.locator('.knowledge-post').first().waitFor()
  assert.equal(await page.locator('.knowledge-form').count(),0)
  assert.equal(await page.getByRole('button',{name:'Xóa bài chia sẻ'}).count(),0)
  assert.equal(await page.getByRole('button',{name:'Chia sẻ tài liệu'}).count(),0)
  user=null
  await page.reload()
  const card=page.locator('.knowledge-post').first()
  await card.waitFor()
  assert.equal(await page.locator('.knowledge-form').count(),0)
  assert.equal(await page.getByRole('button',{name:'Xóa bài chia sẻ'}).count(),0)
  assert.equal(await card.locator('a').getAttribute('href'),'/api/knowledge/900001/file/')
  for(const [width,columns] of [[320,1],[390,1],[768,2],[1366,3]]){
    await page.setViewportSize({width,height:800})
    assert.ok(await page.locator('.knowledge-tools .search').evaluate(label=>{
      const input=label.querySelector('input')
      const start=input.getBoundingClientRect().left+parseFloat(getComputedStyle(input).paddingLeft)
      return start>=label.querySelector('svg').getBoundingClientRect().right+6
    }),'Search text overlaps icon at '+width)
    const posts=page.locator('.knowledge-post')
    assert.equal(await posts.evaluateAll(cards=>cards.filter(c=>c.offsetTop===cards[0].offsetTop).length),columns)
    assert.ok(await posts.evaluateAll(cards=>cards.every(el=>el.scrollWidth<=el.clientWidth+1)),'Post overflow at '+width)
  }
  const article=page.locator('.knowledge-post').last()
  await article.getByRole('button',{name:'Xem thêm'}).click()
  assert.ok(await article.locator('p').evaluate(el=>el.scrollHeight<=el.clientHeight+1))
  await article.getByRole('button',{name:'Thu gọn'}).click()
  await card.getByRole('button',{name:'Đọc tài liệu'}).focus()
  await page.keyboard.press('Enter')
  const dialog=page.getByRole('dialog')
  const checkFit=async()=>{
    await page.waitForFunction(()=>{
      const scroll=document.querySelector('.pdf-scroll[aria-busy=false]')
      const sheet=scroll?.querySelector('canvas')?.getBoundingClientRect()
      const bar=document.querySelector('.pdf-toolbar')?.getBoundingClientRect()
      const controls=document.querySelector('.pdf-pages')?.getBoundingClientRect()
      return sheet?.height>100&&sheet.top>=bar.bottom&&sheet.bottom<=innerHeight&&controls.bottom<=bar.bottom
        &&scroll.scrollHeight<=scroll.clientHeight+1&&scroll.scrollWidth<=scroll.clientWidth+1
    })
    assert.ok(await dialog.evaluate(el=>el.scrollHeight<=el.clientHeight+1&&el.scrollWidth<=el.clientWidth+1))
    assert.ok(await dialog.locator('.pdf-toolbar').evaluate(el=>el.scrollWidth<=el.clientWidth+1))
  }
  await dialog.locator('canvas[aria-label="Trang 1"]').waitFor()
  await checkFit()
  await dialog.locator('.pdf-nav').getByText('Duyệt đồ thị').waitFor()
  await dialog.locator('.pdf-progress').getByText('50%').waitFor()
  await snap('desktop')
  await dialog.locator('.pdf-nav').getByText('Duyệt đồ thị').click()
  await dialog.locator('.pdf-progress').getByText('100%').waitFor()
  await dialog.getByRole('button',{name:'Trang trước'}).click()
  await dialog.getByRole('button',{name:'Trang sau'}).click()
  await dialog.locator('canvas[aria-label="Trang 2"]').waitFor().catch(async error=>{
    console.log('Page navigation failed',errors,await page.locator('body').innerText())
    throw error
  })
  await dialog.getByRole('button',{name:'Phóng to'}).click()
  await dialog.getByText('125%').waitFor()
  await page.waitForFunction(()=>{const el=document.querySelector('.pdf-scroll');return el.scrollHeight>el.clientHeight})
  await dialog.getByRole('button',{name:'Vừa khung'}).click()
  await checkFit()
  await dialog.getByRole('button',{name:'Ẩn mục lục'}).click()
  await dialog.getByRole('button',{name:'Toàn màn hình'}).click()
  await dialog.locator('.pdf-reader[data-full=true]').waitFor()
  await checkFit()
  await dialog.getByRole('button',{name:'Thoát toàn màn hình'}).click()
  await dialog.locator('.pdf-reader[data-full=false]').waitFor()
  await page.keyboard.press('ArrowLeft')
  await dialog.locator('canvas[aria-label="Trang 1"]').waitFor()
  for(const [width,height] of [[320,580],[390,844],[768,800],[844,390],[1024,600],[1366,768]]){
    await page.setViewportSize({width,height})
    await page.waitForTimeout(160)
    await checkFit()
    if(width===390){
      await snap('mobile')
      await dialog.getByRole('button',{name:'Hiện mục lục'}).click()
      await dialog.locator('.pdf-nav').getByText('Duyệt đồ thị').click()
      await dialog.locator('canvas[aria-label="Trang 2"]').waitFor()
      await dialog.locator('.pdf-sidebar').waitFor({state:'hidden'})
    }
    assert.ok(await dialog.evaluate(el=>el.scrollWidth<=el.clientWidth+1),'Reader overflow at '+width)
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow at '+width)
  }
  await page.keyboard.press('Escape')
  await dialog.waitFor({state:'hidden'})
  await card.getByRole('button',{name:'Đọc tiếp trang 2'}).waitFor()
  await card.locator('.knowledge-open').click()
  await dialog.locator('canvas[aria-label="Trang 2"]').waitFor()
  await dialog.locator('.pdf-progress').getByText('100%').waitFor()
  await dialog.getByLabel('Đóng tài liệu').click()
  await page.locator('.knowledge-open').nth(1).click()
  await dialog.locator('.pdf-previews button').first().waitFor()
  await checkFit()
  await dialog.locator('.pdf-previews button').nth(1).click()
  await dialog.locator('canvas[aria-label="Trang 2"]').waitFor()
  await checkFit()
  await snap('landscape')
  await dialog.getByLabel('Đóng tài liệu').click()
  await page.setViewportSize({width:1536,height:696})
  await page.locator('.knowledge-open').nth(2).click()
  await dialog.locator('canvas[aria-label="Trang 1"]').waitFor()
  await dialog.getByRole('button',{name:'Nhóm trang sau'}).click()
  await dialog.locator('.pdf-previews').getByText('Trang 13',{exact:true}).click()
  await dialog.locator('canvas[aria-label="Trang 13"]').waitFor()
  await checkFit()
  const mode=dialog.getByRole('button',{name:'Đọc lớn'})
  const spread=dialog.locator('.pdf-scroll canvas[data-columns="2"]')
  await spread.waitFor()
  const spreadWidth=await spread.evaluate(c=>c.clientWidth)
  await mode.click()
  const single=dialog.locator('.pdf-scroll canvas[data-columns="1"]')
  await single.waitFor()
  const full=await single.boundingBox()
  assert.ok(full.height>625 && spreadWidth/2.022>full.width*1.24)
  await mode.click()
  await spread.waitFor()
  assert.equal(await dialog.locator('.pdf-pages button').count(),2)
  assert.equal(await dialog.getByLabel('Số trang').inputValue(),'13')
  await dialog.getByRole('button',{name:'Trang sau',exact:true}).click()
  await dialog.locator('canvas[aria-label="Trang 14"][data-columns="1"]').waitFor()
  assert.ok(await mode.isDisabled(),'Never split a continuous table')
  await dialog.getByLabel('Số trang').fill('25')
  await dialog.getByLabel('Số trang').press('Enter')
  await dialog.locator('canvas[aria-label="Trang 25"]').waitFor()
  await dialog.getByText('Đã xem 4/25 trang').waitFor()
  assert.ok(await dialog.getByRole('button',{name:'Trang sau',exact:true}).isDisabled())
  await checkFit()
  await page.setViewportSize({width:900,height:580})
  await page.waitForTimeout(200)
  await checkFit()
  await snap('book')
  await dialog.getByLabel('Đóng tài liệu').click()
  await page.locator('.knowledge-open').last().click()
  await dialog.getByText('Văn bản <strong>demo</strong>').waitFor()
  assert.equal(await dialog.locator('pre strong').count(),0)
  await dialog.getByLabel('Đóng tài liệu').click()
  assert.deepEqual(downloads,[])
  const [download]=await Promise.all([page.waitForEvent('download'),card.getByText('Tải về').click()])
  assert.equal(download.suggestedFilename(),filename)
  assert.deepEqual(errors,[])
  console.log('PASS drafts, PDF fit, outline, page previews, progress, keyboard, zoom, fullscreen, mobile, text and download')
} finally { await browser.close() }
