// Check the deployed public API, then use synthetic rows for ratings and pagination.
import assert from 'node:assert/strict'
import { mkdtemp } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { chromium } from 'playwright-core'

const origin='http://127.0.0.1:8080'
const screenshots=process.argv.includes('--screenshots')?await mkdtemp(join(tmpdir(),'ktdoj-users-')):null
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
try {
  const page=await browser.newPage({viewport:{width:1366,height:800}})
  page.setDefaultTimeout(6000)
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  const screen=async (width,name)=>{
    await page.setViewportSize({width,height:800})
    await page.evaluate(()=>document.fonts.ready)
    const overflow=await page.evaluate(()=>Array.from(document.querySelectorAll('html,.top,.users-board,.users-table,th,td'))
      .filter(el=>el.scrollWidth>el.clientWidth+2).map(el=>[el.className||el.tagName,el.scrollWidth,el.clientWidth]))
    assert.deepEqual(overflow,[],'Overflow at '+width+': '+JSON.stringify(overflow))
    if(screenshots&&name)await page.screenshot({path:join(screenshots,name+'.png')})
  }
  if(screenshots)console.log(screenshots)
  const url=origin+'/#/users'
  const input=page.getByRole('searchbox')
  const rows=page.locator('.users-table tbody tr')
  const live=await (await page.request.get(origin+'/api/users/')).json()
  await page.goto(url)
  await page.locator('.users-table table[aria-busy=false]').waitFor()
  assert.equal(await page.locator('.topnav a[aria-current=page]').textContent(),'Người dùng')
  assert.equal(await rows.locator('.users-person').count(),live.items.length)
  await screen(1366,'live')
  if(live.items.length){
    const first=live.items[0]
    await input.fill(first.username)
    await input.press('Enter')
    await rows.first().getByText(first.username,{exact:true}).first().click()
    await page.locator('.pf-person').waitFor()
    await page.locator('.topnav a[href="#/users"]').click()
    await page.locator('.users-table table[aria-busy=false]').waitFor()
  }
  console.log('PASS live board, navigation and public profiles')

  const tiers=['Legendary Grandmaster','International Grandmaster','Grandmaster','Master','Candidate Master','Expert','Specialist','Pupil','Newbie',null]
  const items=Array.from({length:57},(_,i)=>({
    username:i===2?'long_handle_for_contest':'coder_'+(i+1),name:i%3?'Nguyễn Minh Anh':'',
    rating:[3100,2601,2550,2250,2000,1800,1510,1320,850,null][Math.min(i,9)],
    level:tiers[Math.min(i,9)],rank:i+1,pp:121.542-i,solved:325-i,avatar_url:null,
  }))
  const user={id:1,username:items[2].username,permissions:[]}
  await page.route(origin+'/api/session/',route=>route.fulfill({json:{user}}))
  await page.route(origin+'/api/users/**',route=>{
    const params=new URL(route.request().url()).searchParams
    const q=params.get('q')||''
    const result=items.filter(x=>x.username.includes(q))
    const page=Number(params.get('page')||1)
    return route.fulfill({json:{items:result.slice((page-1)*50,page*50),total:result.length,
      page_size:50,pages:Math.max(1,Math.ceil(result.length/50)),page,sort:params.get('sort')||'rating'}})
  })
  await page.reload()
  await page.locator('.users-me').waitFor()
  assert.equal(await rows.count(),50)
  for(const width of [1440,1281,1191,1190,1121,1100,1024,981,980,768,490,390,360,320]){
    await screen(width,[1440,390].includes(width)?'users-'+width:null)
  }
  await page.getByRole('button',{name:'Danh mục'}).click()
  await page.locator('.dropmenu a[href="#/users"]').waitFor()
  await page.keyboard.press('Escape')
  await page.getByRole('link',{name:'Trang sau'}).first().click()
  await rows.first().getByText('coder_51').waitFor()
  assert.equal(await rows.count(),7)
  await input.fill('coder_33')
  await rows.first().getByText('coder_33').waitFor()
  assert.equal(await rows.first().locator('td').first().textContent(),'33')
  await page.getByRole('link',{name:'Điểm PP',exact:true}).click()
  await page.locator('th[aria-sort=descending]').getByText('Điểm PP').waitFor()
  assert.ok(page.url().includes('q=coder_33'))
  await input.fill('no-match')
  await page.getByRole('button',{name:'Xóa tìm kiếm'}).click()
  await rows.first().getByText('coder_1',{exact:true}).waitFor()
  assert.deepEqual(errors,[])
  console.log('PASS rating tiers, rank preservation, pages, sort, empty results and 320–1440 px')
} finally {
  await browser.close()
}
