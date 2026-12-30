import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { join } from 'node:path'
import { tmpdir } from 'node:os'

const root=fileURLToPath(new URL('.',import.meta.url))
const backend=join(root,'../backend')
const python=process.env.VIZ_PYTHON||join(backend,'.venv',process.platform==='win32'?'Scripts/python.exe':'bin/python')
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true})
const page=await browser.newPage({viewport:{width:1366,height:885}})
const base='http://127.0.0.1:8080/'
const user={id:99,username:'tester',name:'Tester',email:'',bio:'',avatar_url:null,staff:false,admin:false,permissions:[]}
const errors=[]
let trace
page.setDefaultTimeout(6500)
page.on('pageerror',e=>errors.push(e.message))
const loc=s=>page.locator(s)
const click=name=>page.getByRole('button',{name,exact:true}).click()
const seek=async i=>{
  const slider=loc('.tv-studio:visible .vz-controls [role=slider]')
  const last=Number(await slider.getAttribute('aria-valuemax'))
  const fromEnd=i>last/2
  await slider.press(fromEnd?'End':'Home')
  const steps=fromEnd?last-i:i
  for(let n=0;n<Math.floor(steps/10);n++)await slider.press(fromEnd?'PageDown':'PageUp')
  for(let n=0;n<steps%10;n++)await slider.press(fromEnd?'ArrowLeft':'ArrowRight')
  assert.equal(await slider.getAttribute('aria-valuenow'),String(i))
}
const snap=async name=>{
  await page.waitForTimeout(380)
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),name+' overflow')
  if(process.env.VIZ_SNAP)await page.screenshot({path:join(tmpdir(),'kt-ui-'+name+'.png')})
}
const run=async (name,pattern)=>{
  await loc('.vz-editor select').selectOption({label:name})
  await click('Tạo bản ghi')
  await loc('.tv-scene').waitFor()
  assert.equal(trace.status,'complete',name)
  const i=trace.events.findIndex(pattern)
  assert.ok(i>=0,name)
  await seek(i)
}
try{
  if(process.env.VIZ_DIST) await page.route(base+'**',r=>{
    const path=new URL(r.request().url()).pathname
    return path==='/'||path.startsWith('/assets/')?r.fulfill({path:join(root,'dist',path==='/'?'index.html':path)}):r.continue()
  })
  await page.route('**/api/session/',r=>r.fulfill({json:{user}}))
  await page.route('**/api/session/presence/',r=>r.fulfill({json:{}}))
  await page.route('**/api/visualization/trace/',r=>{
    const payload=r.request().postDataJSON()
    trace=JSON.parse(execFileSync(python,['-c','import sys,json;from apps.visualization.interpreter import trace;d=json.load(sys.stdin);print(json.dumps(trace(d["code"],d["input"],d["runtime"])))'],
      {cwd:backend,input:JSON.stringify(payload),encoding:'utf8',maxBuffer:4*1024*1024,env:{...process.env,PYTHONUTF8:'1'}}))
    return r.fulfill({json:{...trace,owner:user.id}})
  })
  await page.goto(base+'#/visualize')
  await click('Mã của bạn')
  await click('C++17')
  await run('Ước chung lớn nhất · Euclid',e=>e.operations?.some(o=>o.op==='gcd'))
  assert.match(await loc('.tv-equation').innerText(),/18 % 12 = 6/)
  await snap('euclid')
  await click('Phép chia sau')
  assert.match(await loc('.tv-equation').innerText(),/12 % 6 = 0/)
  await click('Phép chia trước')
  await click('Phát')
  await loc('.tv-equation').filter({hasText:'12 % 6 = 0'}).waitFor()
  await click('Tạm dừng')
  await loc('.tv-vars button').filter({hasText:'tmp'}).click()
  await loc('.tv-history').waitFor()
  await click('Dự đoán')
  await click('Sai')
  await page.getByText(/Chính xác!/).waitFor()
  await click('Debug')
  await loc('.vz-replay').waitFor()
  await click('Mô phỏng')
  await click('Đầu vào')
  await loc('.tv-input textarea').fill('8 12')
  await click('Chạy lại')
  await loc('.tv-input').waitFor({state:'hidden'})
  await seek(4)
  assert.equal(await loc('.tv-output pre').textContent(),'4 5')
  await click('Giảng dạy')
  assert.equal(await loc('.tv-source').count(),0)
  await click('Toàn màn hình')
  await loc('[data-full=true]').waitFor()
  await click('Thoát toàn màn hình')
  await click('Hiện mã')
  await click('Sửa mã và đầu vào')
  await run('Quy hoạch động · Đếm đường đi',e=>e.operations?.some(o=>o.op==='+')&&e.reads&&e.kind==='assign')
  assert.equal(await loc('.tv-grid line').count(),2)
  await snap('dp')
  await click('Sửa mã và đầu vào')
  await run('Tìm kiếm nhị phân',e=>e.kind==='branch')
  assert.ok(await loc('.tv-cell[data-muted=true]').count()===0)
  await seek(trace.events.findLastIndex(e=>e.kind==='branch'))
  assert.ok(await loc('.tv-cell[data-muted=true]').count()>0)
  await snap('search')
  await click('Sửa mã và đầu vào')
  await run('Ngăn xếp và hàng đợi',e=>e.kind==='print')
  assert.equal(await loc('.tv-stack .tv-cell').count(),3)
  assert.equal(await loc('.tv-queue .tv-cell').count(),3)
  await snap('queue')
  await click('Sửa mã và đầu vào')
  await run('BFS · Tìm đường trên lưới',e=>e.coordinate?.action==='push'&&e.coordinate.row===2)
  assert.equal(await loc('.tv-tiles span').count(),20)
  assert.equal(await loc('.tv-tiles [data-kind=wall]').count(),7)
  assert.ok(await loc('.tv-tiles [data-kind=visited]').count()>1)
  assert.ok((await loc('.tv-queue').innerText()).includes('(2, 1)'))
  await snap('bfs-grid')
  await seek(trace.events.length-1)
  assert.equal((await loc('.tv-output pre').textContent()).trim(),'7')
  assert.equal(await loc('.tv-tiles [data-kind=goal] small').textContent(),'7')
  await click('Sửa mã và đầu vào')
  await run('Bitmask · Bật và tắt bit',e=>e.operations?.some(o=>o.op==='|'))
  await loc('.tv-bits').waitFor()
  await click('Sửa mã và đầu vào')
  await run('Giai thừa đệ quy',e=>e.kind==='return')
  assert.equal(await loc('.tv-calls code').count(),5)
  await click('Sửa mã và đầu vào')
  const programs=JSON.parse(execFileSync(python,['-c',`
import json
from tests.check_macro_solutions import contest_source, inputs, simulate
examples=[]
for i in (42,75,125):
    values=inputs(i)[0]
    examples.append([i,contest_source(i)," ".join(map(str,values)),simulate(i,values)["result"].split()])
print(json.dumps(examples))
`],{cwd:backend,encoding:'utf8'}))
  for(const [id,source,input,expected] of programs){
    await loc('.vz-editor .cm-content').click()
    await page.keyboard.press('Control+a')
    await page.keyboard.insertText(source)
    await loc('.vz-run textarea').fill(input)
    await click('Tạo bản ghi')
    await loc('.tv-studio .vz-controls [role=slider]').press('End')
    assert.equal(trace.status,'complete',String(id))
    assert.deepEqual((await loc('.tv-output pre').textContent()).trim().split(/\s+/),expected)
    if(id===42)await loc('.tv-grid-note').filter({hasText:'500 bước'}).waitFor()
    await click('Sửa mã và đầu vào')
  }
  await click('Python')
  await run('BFS · Hàng đợi',e=>e.kind==='print')
  assert.equal(await loc('.tv-net circle').count(),5)
  await snap('bfs')
  await click('Sửa mã và đầu vào')
  await run('DFS · Cây và đệ quy',e=>e.kind==='return')
  assert.equal(await loc('.tv-net circle').count(),6)
  await click('Tự động')
  await loc('.tv-fields select').first().selectOption('calls')
  await loc('.tv-calls').waitFor()
  await page.setViewportSize({width:375,height:812})
  await snap('mobile-calls')
  await click('Xem mã nguồn')
  assert.ok(await loc('.tv-source').isVisible())
  await click('So sánh')
  await loc('.tv-race').waitFor()
  await loc('.tv-input input').fill('8 -3 5 0 5')
  await loc('.tv-studio:visible .vz-controls [role=slider]').press('End')
  for(const panel of await loc('.tv-race section').all()){
    assert.deepEqual(await panel.locator('.tv-cell b').allTextContents(),['-3','0','5','5','8'])
  }
  await snap('mobile-race')
  await loc('.tv-input select').nth(1).selectOption('selection')
  await loc('.tv-studio:visible .vz-controls [role=slider]').press('End')
  assert.deepEqual(await loc('.tv-race section').nth(1).locator('.tv-cell b').allTextContents(),['-3','0','5','5','8'])
  await page.setViewportSize({width:1366,height:885})
  await seek(4)
  await snap('race')
  assert.deepEqual(errors,[])
  console.log('Visualization studio checks passed')
}catch(e){
  console.error(errors,(await loc('body').innerText()).slice(-520))
  throw e
}finally{await browser.close()}
