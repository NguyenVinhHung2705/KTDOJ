import {chromium} from 'playwright-core'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const base='http://127.0.0.1:8080/'
const browser=await chromium.launch({channel:'msedge',headless:true})
const [user,password]=fs.readFileSync(new URL('../.env.demo',import.meta.url),'utf8').trim().split(/\r?\n/).map(row=>row.split('=').slice(1).join('='))
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms))
const session=async ctx=>(await ctx.cookies(base)).find(c=>c.name==='sessionid')
const identity=async ctx=>(await (await ctx.request.get(base+'api/session/')).json()).user?.username
async function start(){
 const ctx=await browser.newContext()
 const page=await ctx.newPage()
 page.setDefaultTimeout(10000)
 await page.goto(base)
 await page.locator('.login-btn').click()
 await page.locator('input[name=username]').fill(user)
 await page.locator('input[name=password]').fill(password)
 const first=page.waitForResponse(r=>r.url().endsWith('/api/session/presence/'))
 await page.locator('.auth-page button[type=submit]').click()
 assert.equal((await first).status(),200)
 await page.locator('.identity').waitFor()
 await sleep(180)
 const cookie=await session(ctx)
 assert.ok(cookie?.httpOnly && Math.abs(cookie.expires-Date.now()/1000-300)<3)
 return {ctx,page,cookie}
}
async function away(){
 const {ctx,page,cookie}=await start()
 await sleep(1700)
 const stop=Date.now()
 await page.close()
 await sleep(850)
 const last=await session(ctx)
 assert.ok(last.expires>cookie.expires && Math.abs(last.expires-stop/1000-300)<3, 'Lần đóng trang chưa gia hạn đủ 300 giây')
 return {ctx,cookie,stop}
}
async function expired(){
 const {ctx,cookie,stop}=await away()
 await sleep(stop+303000-Date.now())
 const next=await ctx.newPage()
 await next.goto(base)
 await next.locator('.login-btn').waitFor({timeout:8000})
 await next.getByText('Phiên đăng nhập đã hết hạn.',{exact:false}).waitFor({timeout:6000})
 assert.equal(await identity(ctx),undefined)
 await ctx.addCookies([{...cookie,expires:Math.floor(Date.now()/1000)+600}])
 assert.equal(await identity(ctx),undefined)
 console.log('PASS >300s, expired notice and server rejects old cookie')
}
async function before(){
 const {ctx,stop}=await away()
 await sleep(stop+296000-Date.now())
 const next=await ctx.newPage()
 await next.goto(base)
 await next.locator('.identity').waitFor({timeout:6500})
 await sleep(10000)
 assert.equal(await identity(ctx),user)
 console.log('PASS return after 296s renewed beyond original expiry')
}
async function open(){
 const {ctx,page}=await start()
 const other=await ctx.newPage()
 await other.goto(base+'#/problem/aplusb')
 await other.locator('.identity').waitFor()
 await page.close()
 await other.reload()
 await other.locator('.identity').waitFor()
 let beats=0
 other.on('response',r=>{if(r.url().endsWith('/api/session/presence/') && r.status()===200)beats++})
 const blank=await ctx.newPage()
 await blank.bringToFront()
 await sleep(304000)
 assert.equal(await identity(ctx),user)
 assert.ok(beats>1)
 console.log('PASS reload, close first tab, background 304s, heartbeats',beats)
 await other.bringToFront()
 await other.locator('.identity').click()
 await other.getByRole('menuitem',{name:'Đăng xuất',exact:true}).click()
 await other.locator('.login-btn').waitFor()
 assert.equal(await identity(ctx),undefined)
 console.log('PASS manual logout')
}
async function tabs(){
 const {ctx,page}=await start()
 const beat=page.waitForResponse(r=>r.url().endsWith('/api/problems/aplusb/presence/')&&r.request().method()==='POST')
 await page.goto(base+'#/problem/aplusb')
 const response=await beat
 assert.equal(response.status(),200)
 const {count}=await response.json()
 assert.ok(count>=1)
 await page.locator('.sd-presence').getByText(count.toLocaleString('vi-VN')+' đang làm',{exact:true}).waitFor()
 console.log('PASS live problem presence')
 const cm=page.locator('.sd-code .cm-content')
 await cm.click()
 await page.keyboard.press('Control+a')
 const code='int main(){return 47;}'
 await page.keyboard.insertText(code)
 await page.waitForFunction(expected=>document.querySelector('.sd-code .cm-content')?.innerText===expected,code)
 const other=await ctx.newPage()
 await other.goto(base)
 await other.locator('.identity').waitFor()
 await other.locator('.identity').click()
 await other.getByRole('menuitem',{name:'Đăng xuất',exact:true}).click()
 await page.locator('.login-btn').waitFor()
 assert.notEqual(await cm.innerText(),code)
 await other.locator('.login-btn').click()
 await other.locator('input[name=username]').fill(user)
 await other.locator('input[name=password]').fill(password)
 await other.locator('.auth-page button[type=submit]').click()
 await page.locator('.identity').waitFor()
 await page.waitForFunction(expected=>document.querySelector('.sd-code .cm-content')?.innerText===expected,code)
 // Simulate cookie eviction while the solve page is open.
 await ctx.clearCookies({name:'sessionid'})
 await page.evaluate(()=>window.dispatchEvent(new Event('focus')))
 await page.locator('.login-btn').waitFor()
 assert.notEqual(await cm.innerText(),code)
 await ctx.close()
 console.log('PASS multi-tab signout, relogin, draft isolation and lost cookie')
}
try {
 const tests=await Promise.allSettled(process.argv.includes('--full')?[expired(),before(),open(),tabs()]:[tabs()])
 for(const t of tests)if(t.status==='rejected'){console.log(t.reason.message);process.exitCode=1}
}finally{await browser.close()}
