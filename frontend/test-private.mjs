// Exercise the local web build without writing to the live database.
import assert from 'node:assert/strict'
import { chromium } from 'playwright-core'

const origin = 'http://127.0.0.1:8080'
const host = { id: 7, username: 'host', permissions: [] }
const player = { id: 9, username: 'player', permissions: [] }
const items = [
  { id: 1, code: 'sum', title: 'Tổng các số', topic: 'Số học', difficulty: 'Dễ', status: '' },
  { id: 2, code: 'graph', title: 'Đường đi ngắn nhất', topic: 'Đồ thị', difficulty: 'Khó', status: 'solved', points: 80, scoring: 'subtasks' },
]
const start = '2032-06-10T18:30:00+07:00'
const end = '2032-06-10T20:30:00+07:00'
const room = { id: 42, title: 'Luyện tập tuần 5', start, end, format: 'IOI', count: 2 }
const browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL || 'msedge', headless: true })
try {
  const page = await browser.newPage({ viewport: { width: 1366, height: 800 }, timezoneId: 'UTC' })
  const errors = []
  const saves = []
  let user = host, token = 'example', joined = false, config
  const link = () => origin + '/#/invite/' + token
  const fits = async () => assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
    'Content overflows at ' + page.url())
  page.setDefaultTimeout(5000)
  page.on('pageerror', error => errors.push(error.message))
  page.on('dialog', dialog => dialog.accept())
  await page.route('**/api/**', route => {
    const request = route.request()
    const path = new URL(request.url()).pathname
    const reply = json => route.fulfill({ json })
    if (path === '/api/session/') return reply({ user })
    if (path === '/api/contests/') return reply({ items: [] })
    if (path === '/api/problems/') return reply({ items })
    if (path === '/api/contests/mine/')
      return reply({ items: [{ ...room, status: 'draft', owner: true, joined: 0 }] })
    if (path === '/api/contests/private/' || path === '/api/contests/42/private/') {
      if (request.method() !== 'GET') {
        const body = request.postDataJSON()
        saves.push({ method: request.method(), body })
        config = { ...body, id: 42, published: body.publish }
      }
      return reply(config)
    }
    if (path === '/api/contests/42/invite/rotate/') {
      token = 'rotated'
      return reply({ url: link() })
    }
    if (path === '/api/contests/invite/preview/' || path === '/api/contests/invite/join/') {
      if (user !== player || request.postDataJSON().token !== token)
        return route.fulfill({ status: 404, json: { error: 'Invalid invite' } })
      if (path.endsWith('/join/')) joined = true
      return reply({ ...room, host: host.username, joined, owner: false, rules: '' })
    }
    if (path === '/api/contests/42/') return reply({
      ...room, now: '2032-06-10T18:00:00+07:00', closes: end, private: true, status: 'upcoming',
      controls: user === host ? { url: link(), members: [] } : null, auto_accept: true, rules: '',
      official: joined ? { id: 77, name: player.username, accepted: true, start, end } : null,
      tasks: [], task_count: 2, board: { rows: [] }, announcements: [], exports: [],
    })
    return reply({})
  })
  await page.goto(origin + '/#/contests')
  await page.getByRole('link', { name: 'Tạo cuộc thi' }).click()
  // The schedule's search field is still present until the hash route changes.
  const title=page.locator('.pc-editor').getByLabel('Tên cuộc thi')
  await title.fill(room.title)
  assert.equal(await title.inputValue(),room.title)
  await page.getByLabel('Bắt đầu').selectOption('later')
  await page.getByLabel('Giờ Việt Nam').fill(start.slice(0, 16))
  await page.getByLabel('Thể thức').selectOption('IOI')
  await page.getByLabel('Đóng băng').fill('15')
  await fits()
  await page.setViewportSize({ width: 390, height: 844 })
  await page.getByRole('button', { name: 'Thêm bài' }).click()
  const search = page.getByLabel('Tên hoặc mã bài')
  await search.fill('do thi')
  assert.equal(await page.locator('.pc-choice').count(),1)
  assert.match(await page.locator('.pc-choice').innerText(),/Đường đi ngắn nhất/)
  await search.fill('tong')
  const choices = page.locator('.pc-choice').getByRole('checkbox')
  await choices.check()
  await search.fill('')
  await page.getByLabel('Trạng thái giải').selectOption('new')
  assert.equal(await choices.count(), 1)
  await page.getByLabel('Trạng thái giải').selectOption('solved')
  await choices.check()
  await fits()
  await page.getByRole('button', { name: 'Xác nhận chọn' }).click()
  await page.getByLabel('Đưa bài A xuống').click()
  await fits()
  await page.getByRole('button', { name: 'Lưu nháp' }).click()
  await page.getByRole('link', { name: 'Tiếp tục soạn' }).click()
  assert.equal(await page.getByLabel('Giờ Việt Nam').inputValue(), start.slice(0, 16))
  assert.match(await page.locator('.pc-order').first().innerText(), /Đường đi ngắn nhất/)
  assert.match(await page.locator('.pc-order').first().innerText(), /80 điểm · Theo subtask/)
  await page.getByRole('button', { name: 'Tạo cuộc thi' }).click()
  const invite = page.getByLabel('Liên kết mời')
  assert.equal(await invite.inputValue(), link())
  assert.deepEqual(saves.map(s => [s.method, s.body.publish]), [['POST', false], ['PATCH', true]])
  for (const { body } of saves) {
    assert.deepEqual(body.problem_ids, [2, 1])
    assert.equal(body.start, start)
    assert.equal(body.format, 'IOI')
    assert.equal(body.freeze_minutes, 15)
  }
  await fits()
  await page.getByRole('button', { name: 'Tạo lại', exact: true }).click()
  await page.getByRole('alertdialog').getByRole('button',{name:'Xác nhận'}).click()
  await page.waitForFunction(() => document.querySelector('[aria-label="Liên kết mời"]')?.value.endsWith('/rotated'))
  const url = await invite.inputValue()
  user = null
  await page.goto(url)
  await page.reload()
  await page.locator('main').getByRole('button', { name: 'Đăng nhập', exact: true }).click()
  await page.waitForURL(/#\/login\/invite%2Frotated/)
  user = player
  await page.reload()
  const join = page.getByRole('button', { name: 'Tham gia', exact: true })
  await join.waitFor()
  assert.equal(page.url(), url)
  await fits()
  await join.click()
  await page.getByText('Đã đăng ký · player').waitFor()
  assert.ok(joined)
  assert.equal(await invite.count(), 0)
  assert.equal(await page.getByText(items[0].title).count(), 0)
  await fits()
  assert.deepEqual(errors, [])
  console.log('Private contest: mobile, picker, order, GMT+7, draft, publish, rotate, login and join OK')
} finally {
  await browser.close()
}
