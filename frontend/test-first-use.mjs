// Use the built UI with isolated accounts and verdicts. Never send a submission to the actual judge.
import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {join} from 'node:path'
import {tmpdir} from 'node:os'

const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
const p=await browser.newPage({viewport:{width:390,height:830}})
const root='http://127.0.0.1:8080/#/'
const user={id:91,username:'long-student-account-for-testing',permissions:[]}
const sum={code:'sum',title:'Tổng hai số',points:10,topic:'Nhập môn',difficulty:'Dễ',ac:0,total:0,lists:[],status:''}
const first={...sum,code:'other',title:'Một bài có tên rất dài để kiểm tra việc xuống dòng khi màn hình nhỏ',topic:'Mảng',ac:10,total:20}
const errors=[],sent=[]
let viewer=null,accepted=false
const click=name=>p.getByRole('button',{name,exact:true}).click()
const shot=async name=>{if(process.argv.includes('--screenshots'))await p.screenshot({path:join(tmpdir(),'kt-ui-'+name+'.png')})}
p.setDefaultTimeout(7000)
p.on('pageerror',e=>errors.push(e.message))
await p.route('**/api/**',route=>{
  const req=route.request(),path=new URL(req.url()).pathname
  const reply=json=>route.fulfill({json})
  if(path==='/api/session/')return reply({user:viewer})
  if(path==='/api/login/'){viewer=user;return reply({user})}
  if(path==='/api/session/presence/')return reply({ok:true})
  if(path==='/api/problems/')return reply({items:[first,{...sum,status:accepted&&viewer===user?'solved':''}],labels:[]})
  if(path.endsWith('/presence/'))return reply({count:1})
  if(path==='/api/problems/sum/'||path==='/api/problems/other/')return reply({
    ...(path.includes('other')?first:sum),sessions:[],now:new Date().toISOString(),locked:false,
    statement:'Cho hai số. Tính tổng.',input:'Hai số nguyên.',output:'Tổng.',memory:256,seconds:1,
    samples:[{input:'2 3\n',output:'5\n'}],languages:{CPP17:'C++17',PY3:'Python 3'},version:1
  })
  if(path==='/api/submit/'){sent.push(req.postDataJSON());return reply({id:sent.length})}
  if(/^\/api\/submissions\/\d+\/$/.test(path)){
    const id=Number(path.split('/')[3]),request=sent[id-1]
    if(!request.preview&&request.source.includes('a+b'))accepted=true
    return reply({...request,id,code:'sum',title:sum.title,state:'D',verdict:request.preview?'RUN':accepted?'AC':'WA',
      output:request.preview?(request.source.includes('cout')?'5\n':''):'',points:accepted?10:0,maximum:10,cases:[],seconds:0.02,memory:1024,
      created:new Date().toISOString(),user:user.username,mine:true,run:id,version:1})
  }
  return reply({items:[]})
})
try{
  await p.goto(root+'problems')
  await p.locator('.practice-pick h2').getByText(sum.title).waitFor()
  await p.locator('.mobile-dock a[href="#/learn"]').click()
  await p.locator('.learn-sample').first().getByText(sum.title).click()
  await click('Viết mã')
  await p.locator('.auth-context').getByText('sum').waitFor()
  await p.getByRole('link',{name:'Quay lại'}).click()
  await p.getByRole('tab',{name:'Đề bài',exact:true}).click()
  await p.locator('.sd-reading h1').getByText(sum.title).waitFor()
  await click('Viết mã')
  await p.locator('input[name=username]').fill('student')
  await p.locator('input[name=password]').fill('mock-only')
  await p.locator('.auth-page button[type=submit]').click()
  await p.waitForURL('**/#/problem/sum?editor=1')
  const editor=p.locator('.cm-content')
  await editor.waitFor({state:'visible'})
  await editor.click()
  await p.keyboard.press('Control+a')
  await p.keyboard.insertText('int main(){return 0;}')
  await click('Chạy thử')
  await click('Sửa mã')
  await editor.click()
  await p.keyboard.press('Control+a')
  const code='#include <iostream>\nint main(){std::cout << 5;}'
  await p.keyboard.insertText(code)
  await click('Chạy thử')
  await p.locator('.preview-help.passed').waitFor()
  assert.equal(sent.length,2)
  await shot('test-pass')
  await click('Nộp bài')
  await p.locator('.next-step').getByText(/Kiểm tra định dạng/).waitFor()
  await shot('test-wa')
  await p.getByRole('link',{name:'Quay lại viết mã'}).click()
  await editor.waitFor()
  assert.equal(await editor.innerText(),code)
  await editor.click()
  await p.keyboard.press('Control+a')
  const corrected='#include <iostream>\nint main(){int a,b; std::cin >> a >> b; std::cout << a+b;}'
  await p.keyboard.insertText(corrected)
  await click('Nộp bài')
  await p.getByRole('link',{name:'Chọn bài tiếp theo'}).click()
  await p.locator('.practice-pick h2').getByText(first.title).waitFor()
  await p.locator('.practice-pick .btn').click()
  await p.locator('.sd-reading h1').getByText(first.title).waitFor()
  await p.getByRole('link',{name:'Kho bài tập'}).click()
  await p.locator('.practice-pick .btn').getByText('Tiếp tục').waitFor()
  for(const width of [320,390,768,981,1031,1171,1366]){
    await p.setViewportSize({width,height:825})
    await p.evaluate(()=>document.fonts.ready)
    if([320,390,1366].includes(width))await shot('student-'+width)
    const overflow=await p.evaluate(()=>[document.documentElement,...document.querySelectorAll('.catalog-scroll,.catalog-filters,.site-head .top,.practice-pick')].filter(el=>el.scrollWidth>el.clientWidth+1).map(el=>el.className||el.tagName))
    assert.deepEqual(overflow,[],'overflow at '+width+': '+overflow)
  }
  const search=p.getByLabel('Tìm bài tập')
  await search.fill('khong co bai nay')
  await click('Tìm lại từ đầu')
  assert.equal(await search.inputValue(),'')
  await p.getByLabel('Độ khó',{exact:true}).selectOption('Dễ')
  await search.fill('tong hai so')
  await click('Bỏ lọc Dễ')
  assert.equal(await search.inputValue(),'tong hai so')
  await search.press('Enter')
  await p.waitForURL('**/#/problem/sum')
  viewer={...user,id:92}
  await p.goto(root+'problems')
  await p.reload()
  await p.locator('.practice-pick .btn').getByText('Bắt đầu').waitFor()
  assert.deepEqual(sent.map(x=>x.preview),[true,true,false,false])
  assert.equal(sent[3].source,corrected)
  assert.deepEqual(errors,[])
  console.log('PASS discovery, login return, editor, run, WA, draft recovery, AC, next problem, filters, user isolation and responsive layout')
}finally{await browser.close()}
