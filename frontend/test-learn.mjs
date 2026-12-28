// Run against the built site. Intercept all API calls to keep learning records isolated.
import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {tmpdir} from 'node:os'
import {join} from 'node:path'

const root='http://127.0.0.1:8080/#/learn'
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
const page=await browser.newPage({viewport:{width:390,height:830}})
page.setDefaultTimeout(6000)
const errors=[],actions=[]
page.on('pageerror',e=>errors.push(e.message))
const stamp='2026-04-01T12:00:00Z'
let user=null,stale=true
const sum={code:'sum',title:'Tổng hai số',difficulty:'Dễ',points:10,topic:1,verdict:'AC',pending:false,excluded:false}
const gcd={...sum,topic:2,title:'Ước chung lớn nhất',code:'gcd',verdict:'WA',difficulty:'Trung bình'}
const last={...gcd,code:'last',title:'Đếm cặp số thỏa mãn điều kiện chia hết của dãy số nguyên dương',pending:true,verdict:null}
const units=['Nhập môn','Số học','Mảng','Xâu ký tự','Sắp xếp và tìm kiếm','Tham lam','Cấu trúc dữ liệu','Quy hoạch động','Đồ thị']
  .map((name,i)=>({
    id:i+1,name,solved:i===0?2:i===1?1:0,total:3,minimum:2,target:2,attempted:i<2?2:0,complete:i===0,
    issue:'',blocked:i>1?[2]:[],lesson:i===0?'Đọc và in số nguyên.':
      'Để tìm ước chung lớn nhất, thay (a, b) bằng (b, a mod b) đến khi b bằng 0. Ví dụ (18, 12) → (12, 6) → (6, 0).',
    mastery:i===0?100:i===1?50:null,strength:i===0?'strong':i===1?'mixed':null,
    problems:i===0?[sum]:i===1?[{...sum,code:'div',topic:2,title:'Chia hết'},gcd,last]:[]
  }))
const assessment={available:true,count:2,items:[],ready:false,changed:false}
const course={version:'v1',units,plan:units.map(u=>u.id),assessment,history:[],
  suggestions:[{...gcd,reason:'Lần chấm gần nhất là WA. Ưu tiên sửa bài này.'}]}
await page.route('**/api/**',route=>{
  const req=route.request(),path=new URL(req.url()).pathname
  const reply=json=>route.fulfill({json})
  if(path==='/api/session/')return reply({user})
  if(path==='/api/problems/')return reply({items:[sum,{...gcd,difficulty:'Dễ'}].map(p=>({
    ...p,lists:[],topic:units[p.topic-1].name,total:0,ac:0,status:''
  }))})
  if(path!=='/api/learning/')return reply({items:[]})
  if(req.method()==='GET')return reply(course)
  const data=req.postDataJSON()
  actions.push(data)
  switch(data.action){
    case 'start': Object.assign(assessment,{started:stamp,items:[sum,last]});break
    case 'finish': assessment.finished=stamp;break
    case 'preview':
      return reply({changed:true,removed:[3],token:'sample',steps:units.slice(0,2).map(u=>({
        topic:u.id,from:null,to:u.id,reason:'Chủ đề cần học để đạt mục tiêu.',problem:u.id===2?gcd:null
      }))})
    case 'apply':
      if(stale){stale=false;return route.fulfill({status:409,json:{detail:'Bản xem trước đã hết hạn.'}})}
      course.plan=[1,2]
      course.history=[{id:1,version:course.version,goal:2,topics:course.plan,created:stamp}]
      break
  }
  return reply(course)
})
const shot=async name=>{
  if(process.argv.includes('--screenshots'))await page.screenshot({path:join(tmpdir(),'kt-reader-learning-'+name+'.png')})
}
const button=name=>page.getByRole('button',{name,exact:true})
const topic=name=>page.locator('.lr-choice').filter({hasText:name})
const lesson=name=>page.locator('#learning-lesson h2').filter({hasText:name}).waitFor()
const fits=async()=>assert.deepEqual(await page.evaluate(()=>[document.documentElement,...document.querySelectorAll('.lr, .lr-dialog, .lr-row, .lr-intro, .lr-intro .btn, .lr-choice')]
  .filter(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+1).map(e=>e.className)),[])
try{
  await page.goto(root)
  await page.locator('.learn-sample').first().waitFor()
  await button('Chọn chủ đề').click()
  await topic('Số học').click()
  await lesson('Số học')
  assert.equal(await page.locator('.learn-sample').getAttribute('href'),'#/problem/gcd')
  await page.locator('.lr-trigger').click()
  await page.keyboard.press('Escape')
  assert.equal(await page.locator('.lr-trigger').getAttribute('aria-expanded'),'false')
  user={id:44,username:'hocsinh',permissions:[]}
  await page.reload()
  await lesson('Số học')
  const primary=page.locator('.lr-intro .btn')
  assert.equal(await primary.getAttribute('href'),'#/problem/gcd')
  assert.match(await primary.innerText(),/Làm lại/)
  await page.locator('.lr-lesson').getByText('Đang chấm').waitFor()
  await page.evaluate(()=>document.fonts.ready)
  for(const width of [1440,1024,768,390,320]){
    await page.setViewportSize({width,height:900})
    await fits()
    await shot(width)
  }
  await page.locator('.lr-trigger').click()
  await topic('Mảng').click()
  await lesson('Mảng')
  await page.locator('.lr-prerequisite').click()
  await lesson('Số học')
  await page.locator('.lr-trigger').click()
  await topic('Nhập môn').click()
  await page.locator('.lr-lesson .lr-row').first().click()
  await page.waitForURL('**/#/problem/sum')
  await page.goBack()
  await lesson('Nhập môn')
  await button('Chủ đề tiếp theo').click()
  await lesson('Số học')
  await button('Mục tiêu').click()
  await page.keyboard.press('Escape')
  await page.locator('.lr-dialog').waitFor({state:'detached'})
  assert.equal(await button('Mục tiêu').evaluate(e=>e===document.activeElement),true)
  await button('Mục tiêu').click()
  await page.locator('.lr-dialog select').selectOption('2')
  await button('Xem trước lộ trình').click()
  await button('Áp dụng lộ trình').waitFor()
  await fits()
  await shot('preview')
  await button('Áp dụng lộ trình').click()
  await page.getByRole('alert').filter({hasText:'hết hạn'}).waitFor()
  await button('Xem trước lộ trình').click()
  await button('Áp dụng lộ trình').click()
  await page.getByText('Đã áp dụng lộ trình mới.').waitFor()
  assert.equal(await page.locator('.lr-choice').count(),2)
  assert.deepEqual(actions.at(-1),{action:'apply',goal:2,token:'sample'})
  await button('Đánh giá đầu vào').click()
  await button('Bắt đầu đánh giá').click()
  const finish=button('Hoàn tất đánh giá')
  await finish.waitFor()
  assert(await finish.isDisabled())
  await fits()
  await shot('assessment')
  await page.locator('.lr-dialog .icon').click()
  assessment.items=[sum,gcd]
  assessment.ready=true
  await button('Cập nhật').click()
  await button('Tiếp tục đánh giá').click()
  await finish.click()
  await button('Kết quả đánh giá').waitFor()
  await page.setViewportSize({width:1440,height:900})
  await page.locator('.lr-tabs').getByText('Tất cả').click()
  await topic('Đồ thị').click()
  await lesson('Đồ thị')
  assert.equal(await primary.count(),0)
  await page.locator('.lr-main').getByText('Gợi ý từ chủ đề khác').waitFor()
  await page.locator('.lr-tabs').getByText('Lộ trình').click()
  await lesson('Số học')
  assert.equal(await page.locator('.lr-main .lr-row[href="#/problem/gcd"]').count(),1)
  course.suggestions=[]
  Object.assign(units[1],{complete:true,solved:2,mastery:100,strength:'strong',
    problems:[units[1].problems[0],{...gcd,verdict:'AC'},{...last,pending:false,title:'A'.repeat(100)}]})
  await button('Cập nhật').click()
  await button('Chọn mục tiêu mới').waitFor()
  await page.setViewportSize({width:320,height:820})
  await page.locator('.lr-trigger').click()
  await topic('Số học').click()
  await lesson('Số học')
  assert.match(await primary.innerText(),/Luyện thêm/)
  await fits()
  assert.deepEqual(errors,[])
  console.log('Learning preview, navigation, assessment, plan changes and narrow layouts passed.')
}finally{await browser.close()}
