// Read-only smoke test against the local site, no login required.
import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'
import { join } from 'node:path'
import { tmpdir } from 'node:os'

const base='http://127.0.0.1:8080/#/'
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
const snapshots=process.argv.includes('--screenshots')
const failures=[]
const screens={
  problems:'.catalog-grid',submissions:'.sb-feed',users:'.users-board',contests:'.ct-filters',learn:'main h1',
  knowledge:'.knowledge',rankings:'.rankings',status:'.metrics',login:'input[name=username]',
  register:'input[name=confirm]','problem/aplusb':'.sd-board',
}
try {
  for (const width of [1366,1024,768,390,320]){
    const page=await browser.newPage({viewport:{width,height:width>=768?860:830},deviceScaleFactor:width>=768?0.75:1})
    page.setDefaultTimeout(8000)
    page.on('pageerror',err=>failures.push([page.url(),err.message]))
    page.on('response',r=>{if(r.status()>=500)failures.push([r.url(),r.status()])})
    for (const [route,selector] of Object.entries(screens)){
      await page.goto(base+route)
      await page.locator(selector).first().waitFor({state:'attached'})
      await page.evaluate(()=>document.fonts.ready)
      await page.waitForTimeout(170)
      const info=await page.evaluate(()=>{
        const root=document.documentElement
        const over=[...document.querySelectorAll('body *')].filter(el=>el.getBoundingClientRect().right>innerWidth+2)
        return {w:root.scrollWidth,over:over.slice(0,5).map(el=>el.tagName+'.'+el.className),errors:[...document.querySelectorAll('.error')].map(x=>x.textContent.slice(0,60))}
      })
      if(info.w>width+1||info.errors.length)failures.push([route,width,info])
      if(snapshots&&[1366,390].includes(width))
        await page.screenshot({path:join(tmpdir(),'kt-ui-'+width+'-'+route.split('/')[0]+'.png')})
      if(['rankings','problems'].includes(route)){
        const viewport=await page.locator('main .table-wrap').first().evaluate(el=>[el.scrollWidth,el.clientWidth])
        assert.ok(viewport[0]<=viewport[1]+1,route+' needs horizontal scrolling at '+width+' '+viewport.join('/'))
      }
      if(route==='problems'){
        const footer=page.locator('footer.site-footer')
        assert.equal(await footer.evaluate(el=>getComputedStyle(el).backgroundColor),'rgb(158, 26, 35)')
        const logo=footer.locator('.brand img')
        assert.equal(await logo.getAttribute('src'),'/logo.jpg')
        assert.ok(await logo.evaluate(img=>img.naturalWidth>0&&getComputedStyle(img).objectFit==='contain'&&getComputedStyle(img).clipPath==='none'))
        assert.deepEqual(await footer.locator('nav a').evaluateAll(links=>links.map(a=>a.hash)),
          ['#/submissions','#/teams','#/proposals','#/status'])
      }
      if(route==='problems'&&width<=768){
        const menu=page.getByRole('button',{name:'Danh mục'})
        await menu.focus()
        await page.keyboard.press('Enter')
        await page.waitForSelector('#site-menu a:focus')
        await page.keyboard.press('ArrowDown')
        await page.waitForSelector('#site-menu a[href="#/submissions"]:focus')
        await page.keyboard.press('Escape')
        await page.waitForSelector('#site-menu',{state:'detached'})
        assert.ok(await menu.evaluate(el=>document.activeElement===el))
      }
      if(route==='contests'){
        await page.getByLabel('Tên cuộc thi').fill('no-match-ktdoj-smoke')
        await page.getByText('Chưa có cuộc thi phù hợp.').waitFor()
        await page.getByRole('button',{name:'Xóa bộ lọc'}).click()
        assert.equal(await page.getByLabel('Tên cuộc thi').inputValue(),'')
      }
      if(route==='rankings'){
        await page.getByLabel('Tìm người dùng').fill('no-match-ktdoj-smoke')
        await page.getByRole('button',{name:'Xóa tìm kiếm'}).click()
        assert.equal(await page.getByLabel('Tìm người dùng').inputValue(),'')
      }
    }
    console.log('Checked',width)
    await page.close()
  }
  assert.deepEqual(failures,[])
} finally {await browser.close()}
