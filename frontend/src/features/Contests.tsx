import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Checkbox } from '@/components/ui/checkbox'
import {Button as UiButton} from '@/components/ui/button'
import {Badge as UiBadge} from '@/components/ui/badge'
import {Input as UiInput} from '@/components/ui/input'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import {Table as UiTable} from '@/components/ui/table'
import {ask} from '@/components/Confirm'
import { Pending } from '../Feedback'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import {
  ArrowLeft, ArrowRight, CalendarDays, Check, ChevronLeft, ChevronRight, Clock3,
  Crown, Download, Flag, History, Megaphone, Plus, Search, Snowflake, Trophy,
  UserPlus, Users, SlidersHorizontal,
} from 'lucide-react'
import { api, useApi, go, dateTime, type PageProps } from '../api/client'
import { PrivatePage, RoomControls, timeVN, type Controls } from './PrivateContest'
import { normal } from './Catalog'
import './Contests.css'

type Status = 'upcoming' | 'live' | 'ended' | 'cancelled'
type Schedule = {
  private?: boolean
  id: number; title: string; format: 'ICPC' | 'VNOJ' | 'IOI'; start: string; end: string
  closes: string; freeze: string | null; frozen: boolean; status: Status; team: boolean
  rated: boolean; auto_accept: boolean; register: boolean; virtual: boolean; reason: string
}
type Entry = {
  id: number; name: string; virtual: boolean; accepted: boolean; rejected: boolean; reason: string
  start: string; end: string; team: number | null; roster: string[]
}
type HistoryEntry = Entry & {
  private: boolean
  title: string; contest: number; format: string; rank: number | null; points: number | null
  cancelled: boolean; frozen: boolean; final: boolean; version: string
}
type Cell = {
  attempts: number; points: number; pending: boolean; solved: boolean; elapsed: number
  penalty: number; first: boolean; wrong?: number
}
type Board = {
  pending: boolean; version: string
  rows: {
    entry_id: number; name: string; points: number; rank: number; time: number
    attempts: number; penalty: number; last: number; cells: Cell[]
  }[]
}
type ReplayBoard = Board & { replay_at: string; elapsed: number; frozen: boolean; finished: boolean }
type Details = Schedule & {
  controls: Controls | null; task_count: number
  now: string; rules: string; limit: number; penalty: number; lso: boolean; ioi_time: boolean
  finalized: boolean; finalized_at: string | null; official: Entry | null; practice: Entry | null
  tasks: { code?: string; title?: string; maximum: number; partial: boolean }[]
  board: Board; virtual_board: ReplayBoard | null; exports: ('csv' | 'zip')[]
  submissions: { pages: number; items: {
    id: number; created: string; problem__code: string; current__state: string | null
    current__verdict: string | null; current__points: number | null
  }[] } | null
  announcements: {
    id: number; title: string; text: string; updated: string; private: boolean
    edited: boolean; code: string | null
  }[]
}
type Member = { id: number; username: string }
type Team = {
  id: number; name: string; owner: number; members: Member[]; invitations: Member[]
  locked: boolean; contests: { id: number; title: string }[]
}
type TeamData = { teams: Team[]; invites: { id: number; name: string; owner: string }[]; limit: number }

const states = { live: 'Đang diễn ra', upcoming: 'Sắp diễn ra', ended: 'Đã kết thúc', cancelled: 'Đã hủy' }
const seconds = (a: string, b: string) => (Date.parse(b) - Date.parse(a)) / 1000
const clockText = (s: number) => [s / 3600, s / 60 % 60, s % 60].map(n => String(Math.floor(n)).padStart(2, '0')).join(':')
const duration = (c: Schedule) => Math.round(seconds(c.start, c.end) / 60) + ' phút'
const taskLetter = (index: number) => index < 26 ? String.fromCharCode(index + 65) : String(index + 1)

function useAction(reload: () => void) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function send(path: string, data: object, done?: () => void) {
    if (busy) return
    setBusy(true)
    setError('')
    try {
      await api(path, data)
      reload()
      done?.()
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }
  return { send, busy, error }
}


function Pager({ page, pages, set }: { page: number; pages: number; set: (n: number) => void }) {
  return pages > 1 ? <div className="row ct-pager">
    <UiButton variant="outline" size="default" className="btn" disabled={page <= 1} onClick={() => set(page - 1)} aria-label="Trang trước"><ChevronLeft /></UiButton>
    Trang {page} / {pages}
    <UiButton variant="outline" size="default" className="btn" disabled={page >= pages} onClick={() => set(page + 1)} aria-label="Trang sau"><ChevronRight /></UiButton>
  </div> : null
}

function Badges({ c, grouped=false }: { c: Schedule; grouped?: boolean }) {
  return <div className="row ct-tags">
    {c.private && <UiBadge variant="secondary" className="badge">Riêng tư</UiBadge>}
    {!grouped&&<span className={'ct-status ct-' + c.status}>{states[c.status]}</span>}
    <UiBadge variant="secondary" className="badge">{c.format}</UiBadge>
    <span>{c.team ? 'Theo đội' : 'Cá nhân'}</span>
    <span>{c.rated ? 'Có Rating' : 'Không Rating'}</span>
  </div>
}

function ScheduleList() {
  const [open, setOpen] = useState(false)
  const [query, setQuery] = useState('')
  const [status, setStatus] = useState('')
  const [format, setFormat] = useState('')
  const [mode, setMode] = useState('')
  const [day, setDay] = useState('')
  const filterCount = [status,format,mode,day].filter(Boolean).length
  const { data, error, reload } = useApi<{ items: (Schedule & { registered: number })[] }>('contests', 30000)
  const order = { live: 0, upcoming: 1, ended: 2, cancelled: 3 }
  const items = data?.items.filter(c => (!status || c.status === status) && (!format || c.format === format)
    && (!mode || (mode === 'virtual' ? c.virtual : mode === 'team' ? c.team : !c.team))
    && (!day || (Date.parse(c.end) > Date.parse(day + 'T00:00') && Date.parse(c.start) <= Date.parse(day + 'T23:59:59')))
    && normal(c.title).includes(normal(query.trim())))
    .sort((a, b) => order[a.status] - order[b.status] || seconds(a.start, b.start) * (a.status === 'ended' ? 1 : -1))

  return <>
    <div className="page-head ct-schedule-head">
      <h1>Cuộc thi</h1>
      <div className="row ct-schedule-actions">
        <UiButton asChild variant="outline"><a className="btn" href="#/contests/history"><History />Lịch sử thi</a></UiButton>
        <UiButton asChild variant="outline"><a className="btn" href="#/teams"><Users />Đội của tôi</a></UiButton>
        <UiButton asChild variant="outline"><a className="btn" href="#/contests/mine">Cuộc thi của tôi</a></UiButton>
        <UiButton asChild variant="default"><a className="btn primary" href="#/contests/new"><Plus />Tạo cuộc thi</a></UiButton>
      </div>
    </div>
    <div className="card ct-filters ct-schedule-filters" data-open={open}>
      <label className="ct-search"><Search /><UiInput type="search" aria-label="Tên cuộc thi" placeholder="Tìm cuộc thi" value={query} onChange={e => setQuery(e.target.value)} /></label>
      <UiButton variant="outline" size="default" className="btn ct-toggle" aria-expanded={open} onClick={()=>setOpen(!open)}>
        <SlidersHorizontal/>Bộ lọc{filterCount?' ('+filterCount+')':''}
      </UiButton>
      <UiNativeSelect inline aria-label="Trạng thái" value={status} onChange={e => setStatus(e.target.value)}>
        <option value="">Mọi trạng thái</option>
        {Object.entries(states).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
      </UiNativeSelect>
      <UiNativeSelect inline aria-label="Thể thức" value={format} onChange={e => setFormat(e.target.value)}>
        <option value="">Mọi thể thức</option>{['ICPC', 'IOI', 'VNOJ'].map(k => <option key={k}>{k}</option>)}
      </UiNativeSelect>
      <UiNativeSelect inline aria-label="Hình thức thi" value={mode} onChange={e => setMode(e.target.value)}>
        <option value="">Mọi hình thức</option><option value="individual">Cá nhân</option>
        <option value="team">Theo đội</option><option value="virtual">Có thể thi ảo</option>
      </UiNativeSelect>
      <UiInput type="date" aria-label="Ngày thi" value={day} onChange={e => setDay(e.target.value)} />
      {(query||format||status||day||mode)&&<div className="row between ct-reset">
        <small role="status">{items?.length??0} cuộc thi</small>
        <UiButton variant="link" size="default" className="link" onClick={()=>{setQuery('');setStatus('');setFormat('');setDay('');setMode('')}}>Xóa bộ lọc</UiButton>
      </div>}
    </div>
    {!items ? <Pending error={error} retry={reload} label="Đang tải lịch thi…"/> : !items.length ? <div className="card empty" role="status">Chưa có cuộc thi phù hợp.</div> :
      Array.from(new Set(items.map(c=>c.status))).map(state=>{
        const group=items.filter(c=>c.status===state)
        return <section className="ct-group" aria-label={states[state]} key={state}>
          <h2>{states[state]} <span>{group.length}</span></h2>
          <div className="card flush">
            {group.map(c => <article key={c.id} className={'ct-event' + (c.status === 'live' ? ' ct-featured' : '')}>
              <div className="ct-date" aria-hidden="true">
                <span>Tháng {new Date(c.start).getMonth() + 1}</span><b>{new Date(c.start).getDate()}</b>
              </div>
              <div className="ct-summary">
                <Badges c={c} grouped/>
                <h2><a href={'#/contests/' + c.id}>{c.title}</a></h2>
                <div className="row muted ct-meta">
                  <span><CalendarDays />{dateTime(c.start)}</span><span><Clock3 />{duration(c)}</span>
                  <span><Users />{c.registered} {c.team ? 'đội' : 'thí sinh'}</span>
                </div>
                {c.reason && <p className="error">{c.reason}</p>}
              </div>
              <UiButton asChild variant={c.status==='live'?'default':'outline'}><a className={'btn' + (c.status === 'live' ? ' primary' : '')} href={'#/contests/' + c.id}>
                {c.status === 'live' ? 'Vào cuộc thi' : c.virtual ? 'Kết quả và thi ảo' : 'Xem chi tiết'}<ArrowRight />
              </a></UiButton>
            </article>)}
          </div>
        </section>
      })}
  </>
}

function PersonalHistory() {
  const [filters, setFilters] = useState({ q: '', kind: '', from: '', to: '' })
  const [page, setPage] = useState(1)
  const { data, error, reload } = useApi<{ items: HistoryEntry[]; pages: number }>(
    'contests/history?' + new URLSearchParams({ ...filters, page: String(page) }),
  )
  function change(key: string, value: string) {
    setFilters({ ...filters, [key]: value })
    setPage(1)
  }
  return <>
    <div className="page-head"><h1>Lịch sử thi</h1><Back /></div>
    <div className="card ct-filters">
      <label className="field">Cuộc thi hoặc đội<UiInput type="search" value={filters.q} onChange={e => change('q', e.target.value)} /></label>
      <label className="field">Hình thức<UiNativeSelect inline value={filters.kind} onChange={e => change('kind', e.target.value)}>
        <option value="">Tất cả</option><option value="official">Chính thức</option>
        <option value="team">Theo đội</option><option value="virtual">Thi ảo</option><option value="private">Phòng riêng</option>
      </UiNativeSelect></label>
      <label className="field">Từ ngày<UiInput type="date" value={filters.from} onChange={e => change('from', e.target.value)} /></label>
      <label className="field">Đến ngày<UiInput type="date" value={filters.to} onChange={e => change('to', e.target.value)} /></label>
    </div>
    {!data ? <Pending error={error} retry={reload}/> : !data.items.length ? <div className="card empty">Chưa có lượt thi phù hợp.</div> :
      <div className="card stack">
        {data.items.map(e => <div key={e.id} className="ct-line">
          <div>
            <a className="ct-link" href={'#/contests/' + e.contest + (e.virtual ? '/virtual' : '')}>{e.title}</a>
            <p>{e.format} · {e.virtual ? 'Thi ảo' : e.private ? 'Phòng riêng' : e.team ? e.name : 'Chính thức'} · {dateTime(e.start)}</p>
            {e.team && <small>Đội hình · {e.roster.join(', ')}</small>}
          </div>
          <div>
            <strong>{e.cancelled ? 'Đã hủy' : e.rejected ? 'Bị từ chối' : !e.accepted ? 'Chờ duyệt' :
              e.points === null ? 'Đã đăng ký' : (e.virtual ? 'Hạng mô phỏng ' : 'Hạng ') + e.rank + ' · ' + e.points + ' điểm'}</strong>
            {e.points !== null && <p className="muted">{e.frozen ? 'Đóng băng' : e.final ? 'Đã chốt' : 'Tạm thời'}</p>}
          </div>
        </div>)}
        <Pager page={page} pages={data.pages} set={setPage} />
      </div>}
  </>
}

function Back() {
  return <UiButton asChild variant="outline"><a className="btn" href="#/contests"><ArrowLeft />Lịch thi</a></UiButton>
}

function Clock({ now, target, label, begins }: { now: string; target: string; label: string; begins?: string }) {
  const [left, setLeft] = useState(() => Math.max(0, Math.ceil(seconds(now, target))))
  useEffect(() => {
    const start = performance.now()
    function tick() {
      setLeft(Math.max(0, Math.ceil(seconds(now, target) - (performance.now() - start) / 1000)))
    }
    tick()
    const timer = window.setInterval(tick, 1000)
    return () => window.clearInterval(timer)
  }, [now, target])
  return <div className="ct-clock"><small>{label}</small>
    <strong>{clockText(left)}</strong>
    {begins && <small>Đã thi {clockText(Math.max(0, seconds(begins, target) - left))}</small>}
  </div>
}

function Rules({ c }: { c: Details }) {
  const showTime = c.private ? timeVN : dateTime
  const method = c.format === 'ICPC'
    ? 'Mỗi bài AC được 1 điểm. Phá hòa theo tổng phút tròn từng bài cộng phạt, sau đó xét mốc giải cuối.'
    : c.format === 'IOI'
      ? 'Với bài có điểm thành phần, lấy điểm thấp nhất trong mỗi nhóm test, rồi cộng mức tốt nhất của từng nhóm qua các lượt. Test độc lập là một nhóm. Quy đổi theo tỉ lệ trên tổng trọng số. ' +
        (c.ioi_time ? 'Bằng điểm xét tổng thời gian.' : 'Bằng điểm thì đồng hạng.')
      : 'Lấy điểm tốt nhất từng bài. Phá hòa theo ' + (c.lso ? 'mốc đạt điểm cuối (LSO)' : 'tổng thời gian') +
        ' cộng phạt, sau đó xét mốc đạt điểm cuối.'
  return <details className="card ct-rules" open={!c.official && c.register}>
    <summary>Điều lệ · {c.format}</summary>
    <p className="ct-text">{c.rules}</p>
    <p>{method} {c.format !== 'ICPC' && 'Điểm làm tròn 3 chữ số thập phân, thời gian tính bằng giây.'}</p>
    {c.format !== 'ICPC' && c.tasks.some(task=>!task.partial) && <p>Bài yêu cầu đúng toàn bộ chỉ có điểm khi một lần nộp vượt qua tất cả các test.</p>}
    {c.format !== 'IOI' && <p>Phạt {c.penalty} phút mỗi lượt trước khi đạt điểm tốt nhất với bài có điểm. Bỏ qua CE, IE và lượt chưa có kết luận.</p>}
    <p>{c.limit ? 'Tối đa ' + c.limit + ' lần nộp mỗi bài.' : 'Không giới hạn số lượt nộp mỗi bài.'} Chỉ nhận bài từ lúc bắt đầu đến trước lúc kết thúc. Lượt bị hủy, lỗi hệ thống hoặc có test bỏ qua cần xử lý trước khi chốt.</p>
    <p>Hạn đăng ký {showTime(c.closes)} · {c.auto_accept ? 'Tự động chấp nhận.' : 'Cần ban tổ chức duyệt.'} {c.team && 'Đội 2–3 người, chốt đội hình khi bắt đầu. Mỗi người chỉ được thi cho một đội.'}</p>
    <p>{c.private ? 'Bảng điểm chỉ dành cho thành viên phòng.' : 'Bảng điểm công khai.'} {c.freeze ? 'Ẩn kết quả mới từ ' + showTime(c.freeze) + ' đến hết giờ, vẫn tiếp tục chấm bài.' : 'Không đóng băng bảng điểm.'}</p>
  </details>
}

function Register({ c, user, requireLogin, reload }: Pick<PageProps, 'user' | 'requireLogin'> & { c: Details; reload: () => void }) {
  const [agreed, setAgreed] = useState(false)
  const [team, setTeam] = useState('')
  const { send, busy, error } = useAction(reload)
  const { data, error: teamError } = useApi<TeamData>(c.team && c.register && user && !c.official ? 'teams' : null)
  const teams = data?.teams.filter(t => t.owner === user?.id)
  const virtual = c.virtual && !c.practice
  if (!virtual && (!c.register || c.official)) return null
  const action = virtual ? 'Bắt đầu thi ảo' : c.team ? 'Đăng ký đội' : 'Đăng ký dự thi'
  function submit(e: FormEvent) {
    e.preventDefault()
    if (!user) return requireLogin()
    const path = 'contests/' + c.id + (virtual ? '/virtual' : '/register')
    void send(path, { confirm: agreed, team: team ? Number(team) : null }, virtual ? () => go(path) : undefined)
  }
  return <form className="card stack ct-join" onSubmit={submit}>
    <h2>{virtual ? 'Luyện lại đề thi' : 'Ghi danh'}</h2>
    {virtual && <p>Thi cá nhân trong {duration(c)}. Bạn sẽ được xếp hạng cùng các thí sinh của kỳ thi gốc theo thời gian đã thi. Phiên này không tính Rating và đồng hồ vẫn chạy khi bạn rời trang.</p>}
    {user && c.team && !virtual && <div className="row">
      <UiNativeSelect inline required aria-label="Đội dự thi" value={team} onChange={e => setTeam(e.target.value)}>
        <option value="">Chọn đội bạn làm đội trưởng</option>
        {teams?.map(t => <option key={t.id} value={t.id} disabled={t.members.length < 2}>{t.name} · {t.members.length} người</option>)}
      </UiNativeSelect><a className="ct-link" href="#/teams">Quản lý đội</a>
    </div>}
    <div className="row ct-spread">
      {user && <label className="row ct-check">
        <Checkbox required checked={agreed} onCheckedChange={checked=> setAgreed(checked===true)} />
        {virtual ? 'Tôi sẵn sàng bắt đầu tính giờ' : 'Tôi đồng ý với điều lệ cuộc thi'}
      </label>}
      <UiButton variant="default" size="default" className="btn primary" disabled={busy}>{user ? action : 'Đăng nhập để ' + action.toLocaleLowerCase()}<ArrowRight /></UiButton>
    </div>
    {(error || teamError) && <Pending error={error || teamError} />}
  </form>
}

function Standings({ c, board, virtual, entry }: { c: Details; board: Board; virtual: boolean; entry: Entry | null }) {
  const [query, setQuery] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const rows = board.rows.filter(row => row.name.toLocaleLowerCase().includes(query.trim().toLocaleLowerCase()))
  const replay = virtual ? c.virtual_board : null
  const final = replay ? replay.finished && !board.pending : c.finalized
  const myRow = useRef<HTMLTableRowElement>(null)
  function jumpToMe() {
    setQuery('')
    requestAnimationFrame(() => {
      myRow.current?.scrollIntoView({ block: 'center', inline: 'start' })
      myRow.current?.focus({ preventScroll: true })
    })
  }
  async function download(kind: string) {
    setError('')
    setBusy(true)
    try {
      const resp = await fetch('/api/contests/' + c.id + '/export/' + kind + '/?version=' + board.version, { cache: 'no-store' })
      if (!resp.ok) throw new Error((await resp.json().catch(() => ({}))).detail || 'Không thể xuất tệp.')
      const link = document.createElement('a')
      link.href = URL.createObjectURL(await resp.blob())
      link.download = 'ket-qua-' + c.id + '-' + board.version + '.' + kind
      link.click()
      window.setTimeout(() => URL.revokeObjectURL(link.href), 1000)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }
  return <div className="card stack">
    <div className="row ct-spread">
      <div>
        <h2 className="row"><Trophy />{virtual ? 'Bảng xếp hạng thi ảo' : 'Bảng xếp hạng'}
          <UiBadge variant="secondary" className="badge">{(replay ? replay.frozen : c.frozen) ? 'Đóng băng' : final ? 'Đã chốt' : 'Tạm thời'}</UiBadge>
        </h2>
        <p className="muted">{replay
          ? (replay.finished ? 'Kết quả sau ' : 'Phát lại đến ') + clockText(replay.elapsed) + ' · ' + dateTime(replay.replay_at)
          : 'Cập nhật ' + new Date(c.now).toLocaleTimeString('vi-VN')}</p>
      </div>
      <div className="row ct-board-tools">
        <UiInput type="search" aria-label="Lọc bảng xếp hạng" placeholder={c.team ? (virtual ? 'Tên đội hoặc thí sinh' : 'Tên đội') : 'Tên thí sinh'} value={query} onChange={e => setQuery(e.target.value)} />
        {replay && <UiButton variant="outline" size="default" className="btn" onClick={jumpToMe}>Đến vị trí của tôi</UiButton>}
        {!virtual && c.exports.map(k => <UiButton variant="outline" size="default" disabled={busy} className="btn" key={k} onClick={() => void download(k)}>
          <Download />{k === 'csv' ? 'Xuất CSV' : 'Bài nộp ZIP'}</UiButton>)}
      </div>
    </div>
    {replay?.frozen && <p className="ct-note"><Snowflake /> Điểm đối thủ đóng băng từ {dateTime(c.freeze!)} của kỳ thi gốc. Điểm của bạn vẫn cập nhật. Toàn bộ kết quả sẽ mở khi hết giờ.</p>}
    {replay && board.rows.length === 1 && <p className="muted">Kỳ thi gốc chưa có thí sinh để so sánh.</p>}
    {error && <Pending error={error} />}
    {board.pending && <p className="ct-note">Có lượt chấm cần xử lý. Điểm được cập nhật khi có kết quả hợp lệ.</p>}
    {!rows.length ? <div className="empty">Chưa có kết quả phù hợp.</div> :
      <div className="table-wrap" tabIndex={0} role="region" aria-label="Bảng điểm cuộc thi"><UiTable embedded className="ct-board">
        <thead><tr><th>Hạng</th><th>{c.team ? (virtual ? 'Đội / Thí sinh' : 'Đội') : 'Thí sinh'}</th><th>Điểm</th>
          <th>Thời gian ({c.format === 'ICPC' ? 'phút' : 'giây'})</th>
          {c.tasks.map((_, i) => <th key={i}>{taskLetter(i)}</th>)}
        </tr></thead>
        <tbody>{rows.map(r => <tr key={r.entry_id} className={r.entry_id === entry?.id ? 'ct-mine' : ''}
          ref={virtual && r.entry_id === entry?.id ? myRow : undefined} tabIndex={virtual && r.entry_id === entry?.id ? -1 : undefined}>
          <td>#{r.rank}</td><td>{r.name} {virtual && r.entry_id === entry?.id && <span className="ct-status ct-virtual">Bạn · Virtual</span>}</td><td><b>{r.points}</b></td>
          <td>{r.time}{r.penalty > 0 && <small>Phạt {r.penalty} phút</small>}</td>
          {r.cells.map((cell, i) => <td key={i} className={cell.solved ? 'ct-solved' : ''}>
            {cell.attempts ? <>
              {cell.first ? <Flag aria-label="Đạt tối đa đầu tiên" /> : cell.solved && <Check aria-label="Đạt tối đa" />}
              {replay && cell.solved && c.format === 'ICPC' ? 'AC' : cell.points}
              <small>{cell.attempts} lượt{replay && !!cell.wrong && ' · ' + cell.wrong + ' sai'}{cell.pending && ' · Chờ'}</small>
              {cell.points > 0 && <small>{Math.floor(cell.elapsed / 60)}′{cell.penalty ? ' + ' + cell.penalty + '′' : ''}</small>}
            </> : '—'}
          </td>)}
        </tr>)}</tbody>
      </UiTable></div>}
    <small className="muted"><Flag /> Đạt tối đa đầu tiên · Thời gian dưới từng bài tính bằng phút, kèm số phút phạt.</small>
  </div>
}

function ContestDetail(props: PageProps) {
  const { parts } = props
  const [page, setPage] = useState(1)
  const path = 'contests/' + parts[1]
  const wantVirtual = parts[2] === 'virtual'
  const { data, error, reload } = useApi<Details>(path + '?page=' + page + '&virtual=' + Number(wantVirtual), 8000)
  const [previous, setPrevious] = useState<Details>()
  useEffect(() => { if (data) setPrevious(data) }, [data])
  useEffect(() => {
    if (!data) return
    const next = [data.start, data.closes, data.freeze, data.end, data.practice?.end]
      .flatMap(value => value ? [seconds(data.now, value)] : [])
    if (wantVirtual && data.virtual_board && data.freeze) next.push(seconds(data.virtual_board.replay_at, data.freeze))
    const boundary = Math.min(...next.filter(value => value > 0))
    if (boundary > 8) return
    const timer = window.setTimeout(reload, boundary * 1000 + 50)
    return () => window.clearTimeout(timer)
  }, [data, reload, wantVirtual])
  const c = data || (error && /fetch|network|load failed/i.test(error) ? previous : undefined)
  if (!c) return <Pending error={error} retry={reload} label="Đang tải cuộc thi…"/>
  if (wantVirtual && !c.virtual_board) return <div className="card stack">
    <p>{c.reason || (props.user ? 'Không tìm thấy phiên thi ảo của bạn.' : 'Đăng nhập để xem phiên thi ảo của bạn.')}</p>
    <div className="row">
      {!props.user && <UiButton variant="default" size="default" className="btn primary" onClick={props.requireLogin}>Đăng nhập</UiButton>}
      <UiButton asChild variant="outline"><a className="btn" href={'#/' + path}>Về kỳ thi chính thức</a></UiButton>
    </div>
  </div>
  const virtual = wantVirtual && !!c.practice && !!c.virtual_board
  const showTime = c.private ? timeVN : dateTime
  const entry = virtual ? c.practice : c.official
  const board = virtual && c.virtual_board ? c.virtual_board : c.board
  const playing = !!entry?.accepted && seconds(entry.start, c.now) >= 0 && seconds(c.now, entry.end) > 0 && !c.reason
  const mine = board.rows.find(r => r.entry_id === entry?.id)
  const current = virtual ? 'virtual' : 'official'
  const header = <div className="row ct-spread">
    <Back />
    {c.private && <UiButton asChild variant="outline"><a className="btn" href="#/contests/mine">Cuộc thi của tôi</a></UiButton>}
    {c.practice && <TabsList variant="line" aria-label="Phiên thi">
      <TabsTrigger value="official">Chính thức</TabsTrigger>
      <TabsTrigger value="virtual">Phiên thi ảo</TabsTrigger>
    </TabsList>}
  </div>
  const details = <>
    {error && <div className="error" role="alert">Mất kết nối. Dữ liệu lưu từ {dateTime(c.now)}. <UiButton variant="outline" size="default" className="btn" onClick={reload}>Thử lại</UiButton></div>}
    <div className="card ct-summary ct-featured">
      <div className="row ct-spread">
        <div>
          {virtual ? <span className="ct-status ct-live">Thi ảo cá nhân · Không Rating</span> : <Badges c={c} />}
          <h1>{c.title}</h1>
          <div className="row ct-meta muted"><span><CalendarDays />{showTime(entry?.start ?? c.start)} – {showTime(entry?.end ?? c.end)}{c.private && ' (GMT+7)'}</span>
            <span><Clock3 />{duration(c)}</span></div>
        </div>
        {c.status === 'upcoming' ? <Clock label="Bắt đầu sau" now={c.now} target={c.start} /> :
          c.status === 'live' || playing ? <Clock label="Thời gian còn lại" now={c.now} target={entry?.end ?? c.end} begins={virtual ? entry?.start : undefined} /> :
          virtual && <UiBadge variant="secondary" className="badge">Phiên đã hết giờ</UiBadge>}
      </div>
      {entry && <div className="ct-note">
        <div className="row ct-spread">
          <strong>{entry.rejected ? 'Bị từ chối' : !entry.accepted ? 'Chờ duyệt' : playing ? 'Đang thi' : virtual ? 'Đã thi' : 'Đã đăng ký'} · {entry.name}</strong>
          {virtual && mine && <strong>Hạng mô phỏng #{mine.rank}/{board.rows.length} · {mine.points} điểm</strong>}
        </div>
        {entry.team && <p>Đội hình · {entry.roster.join(', ')}</p>}
        {entry.reason && <p>{entry.reason}</p>}
      </div>}
    </div>
    {!virtual && c.practice && !c.reason && seconds(c.now, c.practice.end) > 0 &&
      <div className="ct-note row ct-spread">
        <span>Phiên thi ảo của bạn kết thúc lúc {dateTime(c.practice.end)}.</span>
        <UiButton asChild variant="default"><a className="btn primary" href={'#/' + path + '/virtual'}>Tiếp tục thi ảo<ArrowRight /></a></UiButton>
      </div>}
    {c.reason && <div className="error">Cuộc thi đã bị hủy · {c.reason}</div>}
    {c.controls && <RoomControls id={c.id} controls={c.controls} upcoming={c.status==='upcoming'}
      ownEntry={entry?.id} reload={reload}/>}
    {c.frozen && <div className="ct-note row"><Snowflake />Bảng điểm đóng băng từ {showTime(c.freeze!)}. Bài vẫn được chấm, kết quả mở lại khi hết giờ.</div>}
    <Rules c={c} />
    {!error && <Register {...props} c={c} reload={reload} />}
    <div className="ct-columns">
      <div className="card stack">
        <h2>Bộ đề · {c.task_count ?? c.tasks.length} bài</h2>
        {c.status === 'cancelled' ? <p className="muted">Bộ đề đã đóng.</p> : c.status === 'upcoming' || (c.status === 'live' && !entry?.accepted && !c.controls)
          ? <p className="muted">Đề mở khi cuộc thi bắt đầu cho đăng ký đã được chấp nhận.</p>
          : !c.tasks.length ? <p className="muted">Chưa có bài thi.</p> : c.tasks.map((task, i) =>
            <div className="ct-line" key={i}>
              <div className="row">
                <span className="ct-letter">{taskLetter(i)}</span>
                <div><strong>{task.title || 'Bài chưa mở'}</strong>
                  <p className="muted">{mine && mine.cells[i] ? mine.cells[i].points + ' / ' : ''}{task.maximum} điểm{c.format!=='ICPC' && (task.partial?' · Có điểm thành phần':' · Đúng toàn bộ')}</p>
                </div>
              </div>
              {task.code && (playing || !!c.controls || (c.status === 'ended' && (!c.practice || seconds(c.now, c.practice.end) <= 0))) && !error &&
                <UiButton asChild variant={playing?'default':'outline'}><a className={playing ? 'btn primary' : 'btn'} href={'#/problem/' + task.code + (playing ? '/' + entry?.id : '')}>
                  {playing ? 'Làm bài' : c.status === 'live' ? 'Xem đề' : 'Luyện tập'}<ArrowRight /></a></UiButton>}
            </div>)}
      </div>
      <div className="card stack">
        <h2 className="row"><Megaphone />Thông báo</h2>
        {!c.announcements.length && <p className="muted">Chưa có thông báo hay đính chính.</p>}
        {c.announcements.map(a => <article key={a.id} className="ct-message">
          <strong>{a.code && 'Đính chính ' + a.code + ' · '}{a.title}</strong>
          <p className="ct-text">{a.text}</p>
          <small className="muted">{showTime(a.updated)} · {c.private ? 'Trong phòng' : a.private ? 'Thí sinh' : 'Công khai'}{a.edited && ' · Đã sửa'}</small>
        </article>)}
      </div>
    </div>
    {(c.status === 'live' || c.status === 'ended') && <Standings c={c} board={board} entry={entry} virtual={virtual} />}
    {entry?.accepted && c.submissions && <div className="card stack">
      <h2>Bài nộp của tôi</h2>
      {!c.submissions.items.length && <p className="muted">Bạn chưa nộp bài trong phiên này.</p>}
      {c.submissions.items.map(s => <div key={s.id} className="ct-line">
        <a className="ct-link" href={'#/submission/' + s.id}>#{s.id} · {s.problem__code}</a>
        <span className="muted">{dateTime(s.created)}</span>
        <strong>{s.current__verdict || s.current__state || 'Đang chấm'} {s.current__points ?? ''}</strong>
      </div>)}
      <Pager page={page} pages={c.submissions.pages} set={setPage} />
    </div>}
  </>
  if (!c.practice) return <>{header}{details}</>
  return <Tabs className="view-tabs ct-sessions" value={current} activationMode="manual"
    onValueChange={value=>go(value==='virtual'?path+'/virtual':path)}>
    {header}
    <TabsContent className="stack" value={current}>{details}</TabsContent>
  </Tabs>
}

function TeamPanel({ team, owner, reload, limit }: { team: Team; owner: boolean; reload: () => void; limit: number }) {
  const [name, setName] = useState(team.name)
  const [username, setUsername] = useState('')
  const { busy, error, send } = useAction(reload)
  const path = 'teams/' + team.id
  async function act(action: string, person: string, message?: string) {
    if (message && !await ask(message)) return
    void send(path, { action, username: person, confirm: !!message }, () => setUsername(''))
  }
  return <div className="card stack">
    <div className="row ct-spread"><h2>{team.name}</h2>
      <UiBadge variant="secondary" className="badge">{team.members.length} / {limit} thành viên</UiBadge>
    </div>
    {team.contests.map(c => <a className="ct-link" key={c.id} href={'#/contests/' + c.id}>Đã đăng ký · {c.title}</a>)}
    {team.locked && <div className="ct-note">Đội hình đang khóa theo đăng ký thi.</div>}
    {team.members.map(m => <div className="ct-line" key={m.id}>
      <a className="ct-link" href={'#/profile/' + encodeURIComponent(m.username)}>{m.username}</a>
      {team.owner === m.id ? <span className="row muted"><Crown />Đội trưởng</span> : owner && !team.locked &&
        <div className="row">
          {!team.contests.length && <UiButton variant="outline" size="default" className="btn" disabled={busy} onClick={() => act('transfer', m.username, 'Chuyển quyền đội trưởng cho ' + m.username + '?')}>Chuyển quyền</UiButton>}
          <UiButton variant="outline" size="default" className="btn danger" disabled={busy} onClick={() => act('remove', m.username, 'Đưa ' + m.username + ' ra khỏi đội?')}>Loại khỏi đội</UiButton>
        </div>}
    </div>)}
    {owner && !team.locked && <>
      {team.members.length < limit && <form className="ct-inline" onSubmit={e => { e.preventDefault(); act('invite', username) }}>
        <UiInput required maxLength={150} aria-label="Tên đăng nhập người được mời" placeholder="Tên đăng nhập" value={username} onChange={e => setUsername(e.target.value)} />
        <UiButton variant="default" size="default" className="btn primary" disabled={busy}><UserPlus />Gửi lời mời</UiButton>
      </form>}
      <details className="ct-rules">
        <summary>Đổi tên đội</summary>
        <form className="ct-inline" onSubmit={e => { e.preventDefault(); void send(path, { action: 'rename', name }) }}>
          <UiInput required aria-label="Tên mới" minLength={2} maxLength={64} value={name} onChange={e => setName(e.target.value)} />
          <UiButton variant="outline" size="default" className="btn" disabled={busy || name === team.name}>Lưu tên</UiButton>
        </form>
      </details>
    </>}
    {owner && team.invitations.map(m => <div key={m.id} className="ct-line">
      <span>Đang chờ · {m.username}</span><UiButton variant="outline" size="default" className="btn" disabled={busy} onClick={() => act('revoke', m.username)}>Thu hồi</UiButton>
    </div>)}
    {!owner && !team.locked && <div><UiButton variant="outline" size="default" className="btn danger" disabled={busy} onClick={() => act('leave', '', 'Rời đội ' + team.name + '?')}>Rời đội</UiButton></div>}
    {error && <Pending error={error} />}
  </div>
}

function Teams({ user }: PageProps) {
  const { data, error, reload } = useApi<TeamData>('teams', 15000)
  const [name, setName] = useState('')
  const action = useAction(reload)
  return <>
    <div className="page-head">
      <h1>Đội của tôi</h1><Back />
    </div>
    <div className="ct-columns">
      <div className="stack">
        <div className="card stack">
          <h2>Lời mời của bạn</h2>
          {data && !data.invites.length && <p className="muted">Không có lời mời đang chờ.</p>}
          {data?.invites.map(t => <div key={t.id} className="ct-line">
            <div><strong>{t.name}</strong><p className="muted">Đội trưởng · {t.owner}</p></div>
            <div className="row">
              <UiButton variant="default" size="default" className="btn primary" disabled={action.busy} onClick={() => void action.send('teams/' + t.id, { action: 'accept' })}>Chấp nhận</UiButton>
              <UiButton variant="outline" size="default" className="btn" disabled={action.busy} onClick={() => void action.send('teams/' + t.id, { action: 'decline' })}>Từ chối</UiButton>
            </div>
          </div>)}
          {action.error && <Pending error={action.error} />}
        </div>
        {!data ? <Pending error={error} retry={reload}/> : !data.teams.length ? <div className="card empty">Bạn chưa tham gia đội nào.</div> :
          data.teams.map(t => <TeamPanel key={t.id} team={t} limit={data.limit} owner={t.owner === user?.id} reload={reload} />)}
      </div>
      <form className="card stack ct-create" onSubmit={e => { e.preventDefault(); void action.send('teams', { name }, () => setName('')) }}>
        <h2>Tạo đội mới</h2>
        <label className="field">Tên đội<UiInput required minLength={2} maxLength={64} placeholder="Nhập tên đội" value={name} onChange={e => setName(e.target.value)} /></label>
        <UiButton variant="default" size="default" className="btn primary" disabled={action.busy}><Plus />Tạo đội</UiButton>
        <p className="muted">Đội trưởng đăng ký từ 2 đến {data?.limit ?? 3} người. Có thể tham gia nhiều đội, mỗi kỳ chỉ thi cho một đội. Khi thi, đội hình đã chốt được giữ nguyên.</p>
      </form>
    </div>
  </>
}

export default function Contests(props: PageProps) {
  const { parts, user, requireLogin } = props
  const teams = parts[0] === 'teams'
  const history = parts[1] === 'history'
  const roomPage = parts[0] === 'invite' || ['new','mine'].includes(parts[1]) ||
    (parts[2] === 'edit' && /^\d{1,18}$/.test(parts[1]))
  return <div className="ct-root stack" key={parts.join('/') + '-' + (user?.id ?? 0)}>
    {roomPage ? <PrivatePage {...props}/> : (teams || history) && !user ? <div className="card stack">
      <h1>{teams ? 'Đội của tôi' : 'Lịch sử thi'}</h1>
      <p>Đăng nhập để xem {teams ? 'đội và lời mời của bạn' : 'các lượt thi của bạn'}.</p>
      <div className="row"><UiButton variant="default" size="default" className="btn primary" onClick={requireLogin}>Đăng nhập</UiButton><Back /></div>
    </div> : teams ? <Teams {...props} /> : history ? <PersonalHistory /> :
      parts[1] && /^\d{1,18}$/.test(parts[1]) ? <ContestDetail {...props} /> : <ScheduleList />}
  </div>
}
