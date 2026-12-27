// Use the local web build and synthetic standings. Never register a real virtual entry.
import assert from 'node:assert/strict'
import { chromium } from 'playwright-core'

const origin = 'http://127.0.0.1:8080'
const user = { id: 12, username: 'player', permissions: [] }
const at = (day, seconds) => new Date(Date.UTC(2025, 0, day, 8, 0, seconds)).toISOString()
const practice = { id: 77, name: user.username, accepted: true, virtual: true, start: at(2, 0), end: at(2, 7200) }
const solved = { attempts: 2, points: 1, solved: true, pending: false, wrong: 1, penalty: 20, elapsed: 900 }
const empty = { attempts: 0, points: 0, solved: false, pending: false }
const tasks = ['A', 'B'].map(code => ({ code, title: code, maximum: 1 }))
let elapsed = 2100
let signedIn = true
function detail() {
  const finished = elapsed >= 7200
  const rows = [
    { entry_id: 1, name: 'Rival', rank: 1, points: finished ? 2 : 1, time: finished ? 100 : 15,
      cells: [{ ...solved, first: true, attempts: 1, wrong: 0, penalty: 0 }, finished ? solved : empty] },
    { entry_id: 77, name: 'player', rank: 2, points: 1, time: 35, cells: [solved, empty] },
    { entry_id: 2, name: 'player', rank: 3, points: 0, time: 0, cells: [empty, empty] },
  ]
  return {
    id: 42, format: 'ICPC', title: 'Replay', status: 'ended', start: at(1, 0), end: at(1, 7200),
    freeze: at(1, 5400), now: at(2, elapsed), closes: at(1, 7200), tasks, practice: signedIn ? practice : null,
    announcements: [], exports: [], board: { rows: [rows[0], rows[2]] },
    virtual_board: signedIn ? { rows, elapsed, replay_at: at(1, elapsed), frozen: elapsed >= 5400 && !finished, finished } : null,
  }
}

const browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL || 'msedge', headless: true })
try {
  const page = await browser.newPage({ viewport: { width: 1366, height: 800 } })
  const errors = []
  page.setDefaultTimeout(5000)
  page.on('pageerror', e => errors.push(e.message))
  await page.route('**/api/**', route => {
    const url = new URL(route.request().url())
    if (url.pathname === '/api/session/') return route.fulfill({ json: { user: signedIn ? user : null } })
    if (url.pathname === '/api/contests/') {
      const base = { start: at(1,0), end: at(1,7200), registered: 2, rated: false }
      return route.fulfill({ json: { items: [
        { ...base, id: 42, title: 'Luyện tập mở', status: 'ended', format: 'ICPC', team: false, virtual: true },
        { ...base, id: 43, title: 'Đội tuyển', status: 'live', format: 'IOI', team: true, virtual: false },
      ] } })
    }
    if (url.pathname === '/api/contests/history/') return route.fulfill({ json: {
      pages: 1, items: url.searchParams.get('kind')==='private' ? [
        { ...practice, virtual:false, private:true, contest:45, title:'Phòng bạn bè', format:'VNOJ', points:null }
      ] : []
    } })
    if (url.pathname === '/api/contests/42/' && url.searchParams.get('virtual') === '1')
      return route.fulfill({ json: detail() })
    return route.fulfill({ json: {} })
  })
  await page.goto(origin + '/#/contests')
  const mode=page.getByLabel('Hình thức thi')
  const events=page.locator('.ct-event h2')
  await events.first().waitFor()
  await mode.selectOption('team')
  assert.deepEqual(await events.allTextContents(),['Đội tuyển'])
  await mode.selectOption('virtual')
  await page.getByLabel('Tên cuộc thi').fill('luyen tap')
  assert.deepEqual(await events.allTextContents(),['Luyện tập mở'])
  await page.getByLabel('Thể thức').selectOption('IOI')
  await page.getByText('Chưa có cuộc thi phù hợp.').waitFor()
  await page.getByRole('button',{name:'Xóa bộ lọc'}).click()
  assert.equal(await events.count(),2)
  await page.getByRole('link',{name:'Lịch sử thi'}).click()
  await page.getByLabel('Hình thức').selectOption('private')
  await page.getByText('VNOJ · Phòng riêng',{exact:false}).waitFor()
  await page.goto(origin + '/#/contests/42/virtual')
  await page.getByText('Hạng mô phỏng #2/3', { exact: false }).waitFor()
  await page.getByText('Phát lại đến 00:35:00', { exact: false }).waitFor()
  const mine = page.locator('.ct-board .ct-mine')
  assert.match(await mine.innerText(), /Bạn · Virtual/)
  assert.match(await mine.innerText(), /1 sai/)
  const search = page.getByLabel('Lọc bảng xếp hạng')
  await search.fill('rival')
  assert.equal(await page.locator('.ct-board tbody tr').count(), 1)
  await page.getByRole('button', { name: 'Đến vị trí của tôi' }).click()
  await page.waitForFunction(() => document.activeElement.matches('tr.ct-mine'))
  assert.equal(await search.inputValue(), '')
  assert.equal(await page.locator('.ct-board tbody tr').count(), 3)
  assert.equal(await page.locator('.ct-board .ct-solved').count(), 2)
  assert.equal(await page.locator('a[href="#/problem/A/77"]').count(), 1)
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  await page.setViewportSize({ width: 390, height: 844 })
  elapsed = 5400
  await page.getByText('Điểm đối thủ đóng băng', { exact: false }).waitFor({ timeout: 12000 })
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  elapsed = 7200
  await page.reload()
  await page.getByText('Phiên đã hết giờ').waitFor()
  assert.equal(await page.locator('.ct-board .ct-solved').count(), 3)
  assert.equal(await page.locator('a[href="#/problem/A/77"]').count(), 0)
  signedIn = false
  await page.reload()
  await page.getByText('Đăng nhập để xem phiên thi ảo của bạn.').waitFor()
  assert.equal(await page.locator('.ct-board').count(), 0)
  assert.deepEqual(errors, [])
  console.log('Virtual contest: rank, search, polling, freeze, mobile, finish and session expiry OK')
} finally {
  await browser.close()
}
