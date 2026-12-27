// Exercise the web build with synthetic users and grading events.
import assert from 'node:assert/strict'
import { mkdtemp } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { chromium } from 'playwright-core'

const origin='http://127.0.0.1:8080'
const display=process.argv.includes('--screenshots')?await mkdtemp(join(tmpdir(),'ktdoj-feed-')):null
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
const user={id:21,username:'nguyenthanhphong',permissions:[]}
const created=Date.UTC(2026,11,26,10,55)
const titles=['Tổng hai số','Đường đi ngắn nhất','Tháp Lừa','Truy vấn tam giác','Đếm đường đi']
const verdicts=['','AC','WA','PAC','TLE','AC','CE']
const items=Array.from({length:106},(_,i)=>{
  const verdict=verdicts[i%verdicts.length]
  return {id:200-i,user:i%2?user.username:'minh',code:'problem'+i%5,title:titles[i%5],
    entry:null,exam:null,created:new Date(created-i*79000).toISOString(),language:i%2?'PY3':'CPP17',
    state:verdict?verdict==='CE'?'CE':'D':'G',verdict,maximum:100,
    points:!verdict||verdict==='CE'?null:verdict==='AC'?100:verdict==='PAC'?35:0,
    seconds:verdict?0.185:null,memory:verdict?14912:null,
    progress:verdict?null:{state:'G',completed:8,total:20}}
})
try {
  const page=await browser.newPage({viewport:{width:1366,height:850}})
  const errors=[]
  let loggedIn=true, latest
  page.setDefaultTimeout(6000)
  page.on('pageerror',e=>errors.push(e.message))
  await page.route('**/api/**',route=>{
    const {pathname,searchParams:q}=new URL(route.request().url())
    const reply=json=>route.fulfill({json})
    if(pathname==='/api/session/')return reply({user:loggedIn?user:null})
    if(pathname==='/api/submissions/'){
      latest=q
      const selected=items.filter(s=>
        (!q.get('language')||s.language===q.get('language'))&&
        (!q.get('verdict')||(s.verdict||s.state)===q.get('verdict'))&&
        (!q.get('username')||s.user===q.get('username'))&&
        (q.get('mine')!=='1'||s.user===user.username)&&
        (!q.get('q')||s.title.includes(q.get('q'))))
      const total=selected.length, pageNumber=Number(q.get('page')||1)
      const num=v=>selected.filter(s=>s.verdict===v).length
      return reply({items:selected.slice((pageNumber-1)*50,pageNumber*50),page:pageNumber,pages:Math.max(1,Math.ceil(total/50)),
        page_size:50,now:new Date(created+8000),languages:{CPP17:'C++17',PY3:'Python 3'},
        stats:{total,accepted:num('AC'),partial:num('PAC'),pending:num('')}})
    }
    if(pathname.startsWith('/api/submissions/')){
      const s=items.find(x=>x.id===Number(pathname.split('/')[3]))
      return reply({...s,mine:loggedIn&&s.user===user.username,history:[],cases:[],source:null,run:1,version:1})
    }
    return reply({})
  })
  const screen=async width=>{
    await page.setViewportSize({width,height:850})
    await page.evaluate(()=>document.fonts.ready)
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow at '+width)
    if(display&&[390,1366].includes(width))await page.screenshot({path:join(display,width+'.png')})
  }
  await page.goto(origin+'/#/submissions')
  const rows=page.locator('.sb-row')
  await rows.first().getByText(/8\/20 test/).waitFor()
  assert.equal(await rows.count(),50)
  assert.equal(await rows.nth(1).locator('.sb-task').getAttribute('href'),'#/problem/problem1')
  assert.equal(await rows.nth(1).locator('.sb-user').getAttribute('href'),'#/profile/'+user.username)
  assert.match(await rows.nth(1).innerText(),/14.56 MiB/)
  for(const width of [1366,1191,1024,981,910,820,390,320])await screen(width)
  Object.assign(items[0],{verdict:'AC',state:'D',points:100,progress:null})
  await rows.first().getByText('100 / 100').waitFor()
  await page.getByRole('button',{name:'Bộ lọc',exact:true}).click()
  await page.getByLabel('Trạng thái').selectOption('AC')
  await page.getByLabel('Ngôn ngữ').selectOption('PY3')
  await page.getByPlaceholder('Tên hoặc mã bài').fill('Đường đi')
  await page.getByRole('button',{name:'Áp dụng'}).click()
  await page.waitForURL(/verdict=AC/)
  await rows.first().waitFor()
  assert.equal(latest.get('q'),'Đường đi')
  assert.equal(latest.get('language'),'PY3')
  assert.ok((await rows.allInnerTexts()).every(t=>t.includes('Python 3')&&t.includes('AC')&&t.includes('Đường đi')))
  const filtered=page.url()
  await rows.first().locator('.sb-score').click()
  await page.getByRole('heading',{name:/Bài nộp #/}).waitFor()
  assert.equal(await page.getByText('Tải mã nguồn').count(),0)
  await page.getByRole('link',{name:'Danh sách bài nộp',exact:true}).click()
  await page.waitForURL(filtered)
  await screen(1280)
  await page.getByRole('button',{name:'Xóa bộ lọc'}).click()
  await page.waitForURL(origin+'/#/submissions')
  await rows.nth(1).locator('.sb-id').click()
  await page.getByRole('heading',{name:'Bài nộp #199'}).waitFor()
  await page.getByRole('link',{name:'Danh sách bài nộp',exact:true}).click()
  await page.waitForURL(origin+'/#/submissions')
  await page.getByRole('link',{name:'Trang 3',exact:true}).first().click()
  await page.waitForURL(/page=3/)
  await rows.first().waitFor()
  assert.equal(await rows.count(),6)
  await page.getByRole('link',{name:'Của tôi',exact:true}).click()
  await page.getByLabel('Phạm vi bài nộp').selectOption('contest')
  await page.getByRole('button',{name:'Áp dụng'}).click()
  await page.waitForURL(/entry=contest/)
  await rows.first().waitFor()
  assert.equal(latest.get('mine'),'1')
  await page.goto(origin+'/#/submissions/problem1/122')
  await page.waitForFunction(()=>document.querySelector('select[name=entry]')?.value==='122')
  await rows.first().waitFor()
  assert.equal(latest.get('entry'),'122')
  assert.equal(latest.get('problem'),'problem1')
  loggedIn=false
  await page.reload()
  await page.getByRole('heading',{name:'Tất cả bài nộp'}).waitFor()
  assert.equal(await page.getByRole('link',{name:'Của tôi',exact:true}).count(),0)
  assert.deepEqual(errors,[])
  if(display)console.log(display)
  console.log('PASS public and personal submissions, progress, links, filters, pagination and mobile')
} finally {
  await browser.close()
}
