// Read-only smoke checks against Docker. Intercept account and activity requests for the UI scenarios.
import assert from 'node:assert/strict'
import { mkdtemp } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { chromium } from 'playwright-core'

const origin='http://127.0.0.1:8080'
const screenshots=process.argv.includes('--screenshots')?await mkdtemp(join(tmpdir(),'ktdoj-profile-')):null
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
try{
  const page=await browser.newPage({viewport:{width:1900,height:940},colorScheme:'light',hasTouch:true})
  page.setDefaultTimeout(5500)
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  if(screenshots)console.log(screenshots)
  const screen=async (width,name)=>{
    await page.setViewportSize({width,height:width>1200?940:850})
    await page.evaluate(()=>document.fonts.ready)
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Page overflow at '+width)
    const problems=await page.locator('.pf-card,.pf-identity section,.pf-side').evaluateAll(nodes=>
      nodes.filter(n=>n.scrollWidth>n.clientWidth+2).map(n=>n.className))
    assert.deepEqual(problems,[],'Panel overflow at '+width+' '+problems.join(', '))
    if(screenshots&&name)await page.screenshot({path:join(screenshots,name+'.png'),fullPage:true})
  }
  const button=name=>page.getByRole('button',{name,exact:true})
  const link=name=>page.getByRole('link',{name,exact:true})
  const users=(await (await page.request.get(origin+'/api/rankings/')).json()).items
  const real=users.find(u=>u.solved>0)??users[0]
  if(real){
    await page.goto(origin+'/#/profile/'+encodeURIComponent(real.username))
    await page.locator('.pf-person').waitFor()
    assert.equal(await link('Chỉnh sửa hồ sơ').count(),0)
    assert.equal(await page.locator('.pf-dial strong').textContent(),real.solved.toLocaleString('vi-VN'))
    await screen(1366,'live')
    console.log('PASS live profile and ranking agreement')
  }

  const username='laptrinhvien2705'
  const user={id:710,username,permissions:[],avatar_url:null}
  let avatar,uploads=0
  let owner=true,empty=false
  const today='2026-12-26',activity={}
  for(let i=0;i<365;i++)if((i*13%37)<11)activity[new Date(Date.parse(today)-86400000*i).toISOString().slice(0,10)]=1+(i*19%10)
  activity['2024-02-29']=5
  const history=[1401,1428,1388,1260,1304,1281,1234,1350,1337].map((rating,i)=>({
    rating,contest:i+1,title:'Vòng thi '+(i+1),rank:i+3,end:new Date(Date.UTC(2025,i*2,1,12)).toISOString()
  }))
  const items=['Tổng hai số nguyên','Đường đi ngắn nhất','Truy vấn tam giác'].map((title,i)=>({
    title,id:i+1,verdict:'AC',language:i===2?'PY3':'CPP17',code:'bai'+i,created:'2026-11-01T07:00:00Z'
  }))
  const profile={
    username,name:'Nguyễn Vĩnh Hưng',bio:'Mỗi ngày một bài toán.',joined:'2023-02-01',today,activity,days:{'2026-12-26':1},
    solved:546,attempting:26,total:1130,ac:621,partial:17,pp:1536.715,solved_rank:12,rating:1337,level:'Pupil',rating_rank:42,history,
    distribution:Object.fromEntries([1,1,4,7,15,21,30,45,57,48,39,30,24,16,12,10,6,5,4,3,2,2,1,1].map((n,i)=>[1000+i*85,n])),
    topics:{'Số học':212,'Quy hoạch động':184,'Đồ thị':150},languages:{CPP17:482,PY3:89},streak:12,longest_streak:149,
    practice:[{level:'Dễ',solved:411,total:982,beats:99.72},{level:'Trung bình',solved:130,total:2166,beats:56.5},{level:'Khó',solved:5,total:1004,beats:0}],
    recent_ac:items,recent_attempts:[{...items[2],verdict:'WA'}],recent_shared:[items[1]],comment_count:1,
    comments:[{id:1,created:items[0].created,problem__title:'Đếm đường đi',problem__code:'dem'}],
    breakdown:items.map((item,i)=>({...item,points:100,weight:0.98514**i})),
  }
  await page.route(origin+'/api/**',async route=>{
    const path=new URL(route.request().url()).pathname
    const reply=json=>route.fulfill({json})
    if(path==='/api/session/')return reply({user:owner?user:null})
    if(path==='/api/account/avatar/'){
      const request=route.request()
      assert.equal(request.method(),'POST')
      const type=request.headers()['content-type']
      if(type.startsWith('multipart/form-data')){
        const form=await new Response(request.postDataBuffer(),{headers:{'Content-Type':type}}).formData()
        assert.equal(form.get('user'),String(user.id))
        avatar=Buffer.from(await form.get('image').arrayBuffer())
        assert.equal(form.get('image').type,'image/png')
        assert.equal(avatar.readUInt32BE(16),256)
        assert.equal(avatar.readUInt32BE(20),256)
        assert.ok(avatar.length<=512*1024)
        user.avatar_url='/api/avatars/test-'+(++uploads)+'.webp'
      }else{
        assert.deepEqual(request.postDataJSON(),{user:user.id,remove:true})
        user.avatar_url=null
      }
      profile.avatar_url=user.avatar_url
      return reply({avatar_url:user.avatar_url})
    }
    if(path===user.avatar_url)return route.fulfill({body:avatar,contentType:'image/png'})
    if(path==='/api/profile/'+username+'/')return reply(empty?
      {...profile,rating:null,rating_rank:null,solved:0,solved_rank:1,distribution:{0:4},level:null,history:[],today:'2026-01-01',
        activity:{},days:{},longest_streak:0,streak:0,topics:{},languages:{},attempting:0,practice:profile.practice.map(x=>({...x,solved:0,beats:null})),
        name:'',bio:'',total:0,partial:0,ac:0,pp:0,comment_count:0,comments:[],breakdown:[],recent_ac:[],recent_shared:[],recent_attempts:[]}:profile)
    if(path==='/api/problems/')return reply({labels:[],items:[]})
    return reply({items:[]})
  })
  const url=origin+'/#/profile/'+username
  await page.goto(origin+'/?demo=1#/profile/'+username)
  await link('Chỉnh sửa hồ sơ').waitFor()
  assert.equal(await page.locator('.pf-month span').count(),365)
  assert.equal(await page.locator('.pf-bars .pf-highlight').count(),1)
  assert.equal(await page.locator('.pf-dial strong').innerText(),'546')
  await screen(1900,'light')
  const levels=page.locator('.pf-levels button')
  const dial=page.locator('.pf-dial')
  const comparison=dial.locator('.pf-comparison')
  const checkLevel=async (index,percentage)=>{
    await levels.nth(index).hover()
    assert.equal(await comparison.textContent(),'Vượt qua'+percentage+'%')
    assert.equal(await levels.nth(index).getAttribute('aria-pressed'),'true')
    assert.equal(await dial.locator('.pf-progress[opacity="1"]').count(),percentage==='0.00'?0:1)
    assert.equal(await dial.locator(':scope > small').textContent(),'26 đang làm')
  }
  await checkLevel(0,'99.72')
  if(screenshots)await page.locator('.pf-practice').screenshot({path:join(screenshots,'easy.png'),animations:'disabled'})
  await checkLevel(1,'56.50')
  await checkLevel(2,'0.00')
  await dial.hover()
  assert.equal(await dial.locator('strong').innerText(),'546')
  await levels.first().focus()
  await page.keyboard.press('Tab')
  assert.equal(await comparison.textContent(),'Vượt qua56.50%')
  await page.keyboard.press('Escape')
  assert.equal(await comparison.count(),0)
  await page.getByRole('switch',{name:'Giao diện tối'}).click()
  await page.reload()
  await page.locator('html.dark').waitFor({state:'attached'})
  await page.locator('.pf-person').waitFor()
  await screen(1900,'dark')
  await checkLevel(1,'56.50')
  if(screenshots)await page.locator('.pf-practice').screenshot({path:join(screenshots,'medium-dark.png'),animations:'disabled'})
  await dial.hover()
  await button('Xem tất cả huy hiệu').click()
  await page.getByRole('dialog',{name:'Bộ sưu tập huy hiệu'}).waitFor()
  await button('Đóng').click()
  await page.getByLabel('Năm hoạt động').selectOption('2024')
  assert.equal(await page.locator('.pf-month span').count(),366)
  await page.getByText('5 lượt nộp năm 2024').waitFor()
  await page.getByLabel('Năm hoạt động').selectOption('')
  assert.equal(await link('Tất cả bài nộp').getAttribute('href'),'#/submissions?username='+username)
  await page.getByRole('tab',{name:'Đang làm',exact:true}).click()
  await link('Bài nộp #3 · WA · Python 3').waitFor()
  await page.getByRole('tab',{name:'Mã chia sẻ',exact:true}).click()
  assert.equal(await page.locator('.pf-result').getAttribute('href'),'#/submission/2')
  await page.getByRole('tab',{name:'Điểm PP',exact:true}).click()
  assert.equal(await page.locator('.pf-records tbody tr').count(),3)
  await page.getByRole('tab',{name:'Kỳ thi',exact:true}).click()
  assert.equal(await page.locator('.pf-records tbody tr').count(),9)
  await page.getByRole('tab',{name:'Bình luận',exact:true}).click()
  assert.equal(await link('Đếm đường đi').getAttribute('href'),'#/problem/dem?discussion=1')
  await page.getByRole('tab',{name:'AC gần đây',exact:true}).click()
  for(const w of [1440,1366,1201,1190,1024,981,980,875,820,681,650,390,320])await screen(w,[1366,1024,390].includes(w)?'profile-'+w:null)
  await levels.first().tap()
  assert.equal(await comparison.textContent(),'Vượt qua99.72%')
  if(screenshots)await page.locator('.pf-practice').screenshot({path:join(screenshots,'easy-mobile.png'),animations:'disabled'})
  await levels.first().tap()
  assert.equal(await comparison.count(),0)
  await page.waitForFunction(()=>document.querySelector('[data-today]').getBoundingClientRect().right<=innerWidth)
  const edit=button('Đổi ảnh đại diện')
  const file=page.locator('.avatar-dialog input[type=file]')
  const dialog=page.locator('.avatar-dialog')
  const canvas=dialog.locator('canvas')
  const fixture={name:'test.png',mimeType:'image/png',buffer:await page.locator('.pf-practice').screenshot()}
  await edit.click()
  await file.setInputFiles({name:'broken.jpg',mimeType:'image/jpeg',buffer:Buffer.from('broken')})
  await dialog.getByRole('alert').waitFor()
  await file.setInputFiles(fixture)
  await canvas.waitFor()
  await page.keyboard.press('Escape')
  await dialog.waitFor({state:'detached'})
  assert.equal(uploads,0)
  await edit.click()
  await file.setInputFiles(fixture)
  await canvas.waitFor()
  const pixels=()=>canvas.evaluate(c=>c.toDataURL())
  const first=await pixels()
  await page.getByRole('slider',{name:'Thu phóng'}).press('End')
  await canvas.press('ArrowRight')
  const before=await pixels()
  assert.notEqual(first,before)
  const box=await canvas.boundingBox()
  await page.mouse.move(box.x+110,box.y+100)
  await page.mouse.down()
  await page.mouse.move(box.x+160,box.y+120,{steps:4})
  await page.mouse.up()
  assert.notEqual(await pixels(),before)
  assert.ok(await dialog.evaluate(d=>d.scrollWidth<=d.clientWidth))
  if(screenshots)await dialog.screenshot({path:join(screenshots,'avatar-dark.png')})
  await button('Lưu ảnh').click()
  await page.locator('.pf-person .pf-avatar img').waitFor()
  await page.locator('.identity .avatar img').waitFor()
  assert.equal(uploads,1)
  await page.reload()
  await page.locator('.pf-person .pf-avatar img').waitFor()
  owner=false
  await page.reload()
  await page.locator('.pf-person .pf-avatar img').waitFor()
  assert.equal(await edit.count(),0)
  owner=true
  await page.reload()
  await link('Chỉnh sửa hồ sơ').click()
  await page.getByLabel('Tên hiển thị').fill('Bản nháp hồ sơ')
  await edit.click()
  await button('Dùng ảnh mặc định').click()
  await button('Hủy').click()
  await edit.locator('img').waitFor()
  await edit.click()
  if(screenshots)await dialog.screenshot({path:join(screenshots,'avatar-account.png')})
  await button('Dùng ảnh mặc định').click()
  await button('Khôi phục').click()
  await edit.locator('.pf-avatar svg').waitFor()
  assert.equal(await page.locator('.identity .avatar').innerText(),username[0].toUpperCase())
  assert.equal(user.avatar_url,null)
  assert.equal(await page.getByLabel('Tên hiển thị').inputValue(),'Bản nháp hồ sơ')
  console.log('PASS avatar preview, invalid file, cancel, crop, pan, zoom, upload, reload and reset')
  await page.goto(origin+'/?demo=1#/profile/'+username)
  await edit.waitFor()
  await screen(1366)
  await page.locator('.site-head .identity').click()
  await page.getByRole('menuitem',{name:'Bài đã lưu'}).click()
  await page.locator('.catalog').waitFor()
  assert.equal(await page.locator('.pf-page').count(),0)
  assert.ok(page.url().endsWith('problems?saved=1'))
  owner=false
  empty=true
  await page.goto(url)
  await page.locator('.pf-no-rating').waitFor()
  assert.equal(await edit.count(),0)
  await page.getByText('Chưa có bài luyện tập đạt AC.').waitFor()
  await link('Xem cuộc thi').waitFor()
  await page.getByRole('switch',{name:'Giao diện tối'}).click()
  await screen(1366,'empty')
  await levels.first().hover()
  assert.equal(await comparison.textContent(),'Chưa đủ dữ liệu')
  await dial.hover()
  await page.getByLabel('Năm hoạt động').selectOption('2026')
  assert.equal(await page.locator('.pf-future').count(),364)
  assert.ok((await page.locator('[data-today]').boundingBox()).width<14)
  await screen(320)
  assert.deepEqual(errors,[])
  console.log('PASS profile themes, difficulty comparison by hover, keyboard and touch, owner and guest, achievements, rating, AC, tabs, leap year, empty and mobile')
}finally{
  await browser.close()
}
