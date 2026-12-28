// Exercise one-click import without a live publisher, API key, or external traffic.
import assert from 'node:assert/strict'
import { chromium } from 'playwright-core'
import { join } from 'node:path'
import { tmpdir } from 'node:os'

const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
try {
  const origin='http://127.0.0.1:8080'
  const page=await browser.newPage({viewport:{width:1366,height:900}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(6000)
  const user={id:1,username:'demo',admin:true,staff:true,permissions:['problems.add_problem']}
  const posts=[]
  const url='https://oj.vnoi.info/problem/vsteps'
  const items=Array.from({length:3},(_,id)=>({
    id:id+1,updated:new Date().toISOString(),url,provider:'vnoj',external_id:'vsteps',counts:{sample:1,generated:32},
    state:id===2?'published':'review',selectable:!id,title:'Bậc thang '+id,code:id===2?'vnoj-vsteps':null,
    progress:{stage:id===2?'published':'verify',calls:3,coverage:['maximum']},
  }))
  const job={id:'12345678',mode:'scan',automatic:true,active:1,counts:{published:1},created:new Date().toISOString(),start:1,limit:10,pages:1,scanned:1,total:2,skipped:1,state:'listed'}
  let granted=false
  let lastCall=false
  const settings={default:'baseline',model:'',recent:[],daily_limit:null,revision:0,used:2,allowed:null,notice:''}
  const model='gemini-4-hydrogen'
  const catalog={day:'2026-12-27',checked:new Date().toISOString(),pending:false,error:'',rows:[
    {id:model,listed:true,tokens:65536,result:'ok',attempts:2,external:0,rpd:null,estimate:null},
    {id:'gemini-4-neon',listed:true,tokens:65536,result:'429',retry_at:new Date(Date.now()+600000).toISOString(),
      attempts:3,external:0,rpd:7,estimate:4},
  ]}
  settings.catalog=catalog
  const modelPosts=[]
  const changes=[]
  await page.route(origin+'/api/**',route=>{
    const req=route.request()
    const path=new URL(req.url()).pathname
    if(path==='/api/manage/')return route.fulfill({json:{sections:[{key:'problems',title:'Kho bài',items:[{key:'problems.problem',label:'Bài tập',url:'#/manage/problems.problem',add:'#/manage/problems.problem/new'}]}]}})
    if(path==='/api/session/')return route.fulfill({json:{user}})
    if(path==='/api/manage/imports/1/')return route.fulfill({json:{...items[0],payload:{title:'Bậc thang'},
      original:{},verification:{},groups:[],tests:[{origin:'sample',sample:true,input:'1',output:'1',size:2}]}})
    if(path==='/api/manage/imports/ai-models/'){
      const data=req.postDataJSON()
      modelPosts.push(data)
      if(data.model){
        Object.assign(catalog.rows[0],{rpd:data.rpd,estimate:data.rpd-2-data.external})
        settings.revision++
      }
      return route.fulfill({json:catalog})
    }
    if(path==='/api/manage/imports/ai-settings/'){
      const data=req.postDataJSON()
      changes.push(data)
      Object.assign(settings,data,{revision:settings.revision+1})
      if(data.model)settings.recent=[data.model]
      return route.fulfill({json:settings})
    }
    if(path==='/api/manage/imports/3/')return route.fulfill({json:{...items[2],payload:{reference:'ref'},
      original:{},programs:{generator:'print(42)'},tests:[{origin:'sample',input:'2',output:'4',size:2}]}})
    if(path==='/api/manage/imports/crawls/'){
      if(req.method()==='POST'){
        posts.push(req.postDataJSON())
        return route.fulfill({json:{id:job.id,skipped:0,results:[]}})
      }
      return route.fulfill({json:{jobs:[job]}})
    }
    if(path==='/api/manage/imports/')return route.fulfill({json:{items,count:3,max_memory:1024,topics:[],algorithms:[],ai_ready:true,
      auto_notice:lastCall?'Chỉ còn 1 lượt AI.':'',ai_settings:settings,auto_sources:granted?['vnoj']:[]}})
    return route.fulfill({json:{}})
  })
  const button=page.getByRole('button',{name:'Nhập đề tự động',exact:true})
  await page.goto(origin+'/#/imports')
  await page.locator('.imp-choice').first().waitFor()
  assert.ok(await button.isDisabled())
  granted=true
  await page.reload()
  await page.locator('.imp-choice').first().waitFor()
  const configure=page.getByRole('button',{name:'Đổi model'})
  await configure.click()
  await page.locator('.imp-ai select').selectOption('@new')
  await page.getByRole('textbox',{name:'ID model'}).fill('demo-small')
  await page.locator('.imp-ai input[type=number]').fill('1')
  await page.getByText('Với 1 lượt mỗi ngày',{exact:false}).waitFor()
  await page.locator('.imp-ai input[type=number]').fill('8')
  for(const width of [1366,768,390,320]){
    await page.setViewportSize({width,height:900})
    if(process.argv.includes('--screenshots')) await page.screenshot({path:join(tmpdir(),'ktdoj-auto-'+width+'.png')})
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Overflow at '+width)
  }
  await page.getByRole('button',{name:'Lưu cấu hình AI'}).click()
  await page.locator('.imp-ai code').filter({hasText:'demo-small'}).waitFor()
  assert.deepEqual(changes,[{model:'demo-small',daily_limit:8,revision:0}])
  await configure.click()
  await page.locator('.imp-ai select').selectOption('')
  await page.locator('.imp-ai input[type=number]').fill('')
  await page.getByRole('button',{name:'Lưu cấu hình AI'}).click()
  await page.locator('.imp-ai code').filter({hasText:'baseline'}).waitFor()
  assert.deepEqual(changes[1],{model:'',daily_limit:null,revision:1})
  await page.locator('.ai-catalog summary').click()
  await page.getByText('Chưa rõ RPD').waitFor()
  assert.ok(await page.getByLabel('Chọn gemini-4-neon').isDisabled())
  await page.getByRole('button',{name:'Đồng bộ Gemini'}).click()
  await page.getByRole('checkbox',{name:'Có gói miễn phí'}).check()
  assert.equal(await page.locator('.ai-model').count(),1)
  await page.getByLabel('Chọn '+model).click()
  assert.equal(await page.locator('.imp-ai select').inputValue(),model)
  await page.locator('.imp-ai form').getByRole('button',{name:'Hủy'}).click()
  await page.getByLabel('Nhập RPD cho '+model).click()
  await page.getByLabel('Hạn mức mỗi ngày').fill('10')
  await page.getByLabel('Lượt chưa được KTDOJ').fill('1')
  for(const width of [1366,768,390,320]){
    await page.setViewportSize({width,height:900})
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Model overflow at '+width)
  }
  await page.getByRole('button',{name:'Lưu ước tính'}).click()
  await page.getByText('Còn ≈ 7 / 10').waitFor()
  assert.deepEqual(modelPosts,[{action:'refresh'},{model,revision:2,rpd:10,external:1,day:catalog.day}])
  await page.locator('.ai-catalog summary').click()
  assert.equal(posts.length,0)
  await button.click()
  await page.getByText('Đã xếp hàng.',{exact:false}).waitFor()
  assert.deepEqual(posts[0],{automatic:true,ai:false,start:1,pages:1,limit:10,editorials:true})
  await page.getByText('Dán URL bài').click()
  await page.getByPlaceholder(url,{exact:true}).fill(url)
  await button.click()
  await page.getByText('Chọn bài chờ duyệt trên trang').click()
  await page.getByText('Xử lý tự động bài đã chọn (1)').click()
  await page.getByText('Đã xếp hàng 1 bài.',{exact:false}).waitFor()
  assert.deepEqual(posts.slice(1),[{automatic:true,urls:[url]},{automatic:true,ids:[1]}])
  assert.equal(await page.getByText('Xem bài',{exact:true}).getAttribute('href'),'#/problem/vnoj-vsteps')
  await page.locator('a[href="#/imports/3"]').click()
  await page.getByText('Dữ liệu kiểm chứng',{exact:false}).click()
  await page.getByText('Bộ sinh test',{exact:true}).click()
  assert.equal(await page.getByLabel('Bộ sinh test').inputValue(),'print(42)')
  await page.getByText('Danh sách nhập').click()
  await page.locator('.imp-choice').first().waitFor()
  lastCall=true
  settings.daily_limit=1
  settings.used=0
  await page.reload()
  await page.getByText('Chỉ còn 1 lượt AI.').waitFor()
  assert.ok(await button.isDisabled())
  await page.getByText('Chọn bài chờ duyệt trên trang').click()
  assert.ok(await page.getByText('Xử lý tự động bài đã chọn (1)').isDisabled())
  await page.locator('a[href="#/imports/1"]').click()
  await page.getByText('Còn 1 lượt AI hôm nay.',{exact:false}).waitFor()
  assert.ok(await page.getByRole('button',{name:'Gửi đề cho AI',exact:true}).isEnabled())
  items[0].ai_resume=true
  await page.reload()
  await page.getByRole('button',{name:'Sinh tiếp test',exact:true}).waitFor()
  items[0].ai_retry_at=new Date(Date.now()+60000).toISOString()
  items[0].state='ai_pending'
  await page.reload()
  await page.getByText('Tự thử lại từ',{exact:false}).waitFor()
  assert.ok(await page.getByRole('button',{name:'Hủy tác vụ'}).isEnabled())
  items[0].state='review'
  items[0].ai_retry_at=null
  await page.getByText('Danh sách nhập').click()
  await page.locator('.imp-choice').first().waitFor()
  user.admin=false
  await page.reload()
  await page.locator('.imp-choice').first().waitFor()
  assert.equal(await button.count(),0)
  assert.equal(await configure.count(),0)
  assert.deepEqual(errors,[])
  console.log('PASS automatic scan, URL, selection, source permissions, single-call review and responsive layout')
} finally {await browser.close()}
