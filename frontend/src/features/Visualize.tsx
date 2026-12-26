import { useEffect, useMemo, useRef, useState } from 'react'
import CodeMirror from '@uiw/react-codemirror'
import ArrayStage from './ArrayStage'
import ArrayMemory, { type Access, type Value } from './ArrayMemory'
import { languages, samples } from './traceSamples'
import {
  ArrowRight, BarChart3, Code2,
  Layers, Pencil, Play, RotateCcw, Shuffle, Terminal,
} from 'lucide-react'
import { api, type PageProps } from '../api/client'
import './Visualize.css'

import { usePlayback, Controls, Source, type Visit } from './Playback'
import Library from './Library'

const algorithms = {
  bubble: {
    name: 'Sắp xếp nổi bọt', cost: 'O(n²)', sample: '64 28 81 45 19 72 36 55',
    intro: 'So sánh hai phần tử kề nhau. Sau mỗi lượt, phần tử lớn nhất còn lại nằm đúng vị trí.',
    code: `cuối ← n − 1
khi cuối > 0
  với j từ 0 đến cuối − 1
    nếu a[j] > a[j + 1]
      đổi a[j] và a[j + 1]
  cuối ← cuối − 1
trả về a`,
  },
  selection: {
    name: 'Sắp xếp chọn', cost: 'O(n²)', sample: '48 17 92 61 38 29 75 50',
    intro: 'Mỗi lượt tìm giá trị nhỏ nhất trong phần chưa sắp xếp rồi đưa nó về đầu phần đó.',
    code: `i ← 0
khi i < n − 1
  m ← i
  với j từ i + 1 đến n − 1
    nếu a[j] < a[m]
      m ← j
  nếu m ≠ i, đổi a[i] và a[m]
  i ← i + 1
trả về a`,
  },
  binary: {
    name: 'Tìm kiếm nhị phân', cost: 'O(log n)', sample: '9 14 23 31 45 58 63 72 81',
    intro: 'Mảng cần được sắp tăng dần. So sánh với phần tử giữa để loại một nửa khoảng tìm kiếm.',
    code: `L ← 0, R ← n − 1
khi L ≤ R
  M ← (L + R) div 2
  nếu a[M] = x, trả về M
  nếu a[M] < x
    L ← M + 1
  ngược lại, R ← M − 1
trả về −1`,
  },
  stack: {
    name: 'Đảo mảng bằng ngăn xếp', cost: 'O(n)', sample: '38 65 25 47 84 52',
    intro: 'Ngăn xếp lấy ra phần tử vào sau cùng trước. Đẩy lần lượt rồi lấy ra để đảo thứ tự mảng.',
    code: `S ← ngăn xếp rỗng
với mỗi giá trị trong a
  S.push(giá trị)
với i từ 0 đến n − 1
  a[i] ← S.pop()
trả về a`,
  },
}
type Algorithm = keyof typeof algorithms
type Bar = { id: number; value: number }
type Step = Visit & {
  bars: Bar[]; focus: Record<number, string>; fixed: number[]; faded: number[]
  checks: number; moves: number; tray: Bar[]
}

function simulate(type: Algorithm, values: number[], target: number) {
  const bars = values.map((value, id) => ({ id, value }))
  const n = bars.length
  const all = bars.map(b => b.id)
  const steps: Step[] = []
  const fixed: number[] = []
  const tray: Bar[] = []
  let faded: number[] = []
  let checks = 0
  let moves = 0
  function add(line: number, label: string, focus: Record<number, string> = {}, done = fixed) {
    steps.push({ line, label, first: true, bars: [...bars], focus, fixed: [...done], faded: [...faded],
      checks, moves, tray: [...tray] })
  }
  function swap(i: number, j: number) {
    const tmp = bars[i]
    bars[i] = bars[j]
    bars[j] = tmp
    moves++
  }
  if (type === 'binary') {
    let l = 0
    let r = n - 1
    add(1, `Tìm ${target} trong mảng đã sắp xếp.`)
    while (l <= r) {
      add(2, `Xét đoạn từ chỉ số ${l} đến ${r}.`, l === r ? { [l]: 'L,R' } : { [l]: 'L', [r]: 'R' })
      const m = Math.floor((l + r) / 2)
      const mid = bars[m].value
      add(3, `Chỉ số giữa M = ⌊(${l} + ${r}) / 2⌋ = ${m}.`, { [m]: 'M' })
      checks++
      if (mid === target) {
        add(4, `Tìm thấy ${target} tại chỉ số ${m}.`, {}, [m])
        return steps
      }
      add(4, `${mid} khác ${target}. Tiếp tục thu hẹp khoảng tìm.`, { [m]: 'M' })
      checks++
      add(5, `${mid} ${mid < target ? '<' : '>'} ${target}.`, { [m]: 'M' })
      if (mid < target) l = m + 1
      else r = m - 1
      faded = all.filter(i => i < l || i > r)
      add(mid < target ? 6 : 7, mid < target ? `Dịch biên trái đến ${l}.` : `Dịch biên phải đến ${r}.`)
    }
    add(8, `Không tìm thấy ${target}. Kết quả là −1.`)
  } else if (type === 'stack') {
    add(1, 'Tạo một ngăn xếp rỗng.')
    for (const b of bars) {
      add(2, `Đọc phần tử ở chỉ số ${b.id}.`, { [b.id]: 'i' })
      tray.push(b)
      moves++
      faded.push(b.id)
      add(3, `Đẩy ${b.value} lên đỉnh ngăn xếp.`, { [b.id]: '↑' })
    }
    for (let i = 0; i < n; i++) {
      add(4, `Chuẩn bị ghi vào vị trí ${i}.`, { [i]: 'i' })
      const top = tray.pop()!
      bars[i] = { id: n + i, value: top.value }
      moves++
      fixed.push(i)
      faded = all.slice(i + 1)
      add(5, `Lấy ${top.value} từ đỉnh và ghi vào vị trí ${i}.`)
    }
    add(6, 'Đã đảo thứ tự mảng. Ngăn xếp trở về rỗng.')
  } else if (type === 'bubble') {
    add(1, `Bắt đầu với ${n} phần tử. Đặt biên phải tại ${n - 1}.`)
    for (let end = n - 1; end > 0; end--) {
      add(2, `Lượt ${n - end} · Xét các chỉ số từ 0 đến ${end}.`, { [end]: 'cuối' })
      for (let j = 0; j < end; j++) {
        const pair = { [j]: 'j', [j + 1]: 'j+1' }
        const a = bars[j].value
        const b = bars[j + 1].value
        add(3, `Chọn cặp phần tử ở chỉ số ${j} và ${j + 1}.`, pair)
        checks++
        add(4, a > b ? `${a} > ${b}. Cần đổi chỗ.` : `${a} ≤ ${b}. Giữ nguyên thứ tự.`, pair)
        if (a > b) {
          swap(j, j + 1)
          add(5, `Đổi chỗ ${a} và ${b}.`, pair)
        }
      }
      fixed.push(end)
      add(6, `${bars[end].value} đã ở đúng vị trí. Thu hẹp biên phải.`)
    }
    add(7, 'Hoàn tất. Mảng đã được sắp xếp tăng dần.', {}, all)
  } else {
    add(1, 'Bắt đầu từ vị trí đầu tiên.')
    for (let i = 0; i < n - 1; i++) {
      let m = i
      add(2, `Xét đoạn bắt đầu tại ${i}.`, { [i]: 'i' })
      add(3, `Tạm chọn ${bars[i].value} làm giá trị nhỏ nhất.`, { [i]: 'm' })
      for (let j = i + 1; j < n; j++) {
        const pair = { [m]: 'm', [j]: 'j' }
        add(4, `Xét phần tử ở chỉ số ${j}.`, pair)
        const less = bars[j].value < bars[m].value
        checks++
        add(5, `${bars[j].value} ${less ? '<' : '≥'} ${bars[m].value}.`, pair)
        if (less) {
          m = j
          add(6, `Giá trị nhỏ nhất tạm thời là ${bars[m].value}.`, { [m]: 'm' })
        }
      }
      if (m !== i) swap(m, i)
      add(7, m !== i ? `Đổi chỗ hai phần tử ở ${i} và ${m}.` : 'Phần tử này đã đúng vị trí.', { [i]: 'i', [m]: 'm' })
      fixed.push(i)
      add(8, `Cố định giá trị ${bars[i].value} tại ${i}.`)
    }
    add(9, 'Hoàn tất. Mảng đã được sắp xếp tăng dần.', {}, all)
  }
  return steps
}

function Scene({ type, steps, active }: { type: Algorithm; steps: Step[]; active: boolean }) {
  const player = usePlayback(steps, active)
  const snap = steps[player.at]
  const { bars } = snap
  const meta = algorithms[type]
  return <div className="vz-scenes">
    <div className="card vz-stage">
      <div className="vz-between">
        <h2>{meta.name}</h2><span className="vz-pill">{meta.cost}</span>
      </div>
      <div className="vz-stats">
        {type !== 'stack' && <span>So sánh <b>{snap.checks}</b></span>}
        {type !== 'binary' && <span>{type === 'stack' ? 'Thao tác' : 'Đổi chỗ'} <b>{snap.moves}</b></span>}
        <span>Phần tử <b>{bars.length}</b></span>
      </div>
      <ArrayStage type={type} steps={steps} at={player.at} />
      <div className="vz-event"><ArrowRight />{snap.label}</div>
      <Controls player={player} />
    </div>
    <div className="card vz-guide">
      <Source code={meta.code} player={player} />
      <div className="vz-note"><h3>Ý tưởng</h3><p>{meta.intro}</p></div>
    </div>
  </div>
}

function Demo({ active }: { active: boolean }) {
  const [type, setType] = useState<Algorithm>('bubble')
  const [raw, setRaw] = useState(algorithms.bubble.sample)
  const [target, setTarget] = useState('63')
  const binary = type === 'binary'
  const { steps, error } = useMemo(() => {
    const fail = (error: string) => ({ steps: [], error })
    if (!/^\s*\d+(?:(?:\s*,\s*|\s+)\d+)*\s*$/.test(raw))
      return fail('Nhập các số nguyên cách nhau bằng dấu cách hoặc dấu phẩy.')
    const values = raw.trim().split(/[\s,]+/).map(Number)
    if (values.length > 14 || values.some(v => v < 1 || v > 99))
      return fail('Mảng cần từ 1 đến 14 số nguyên, mỗi số từ 1 đến 99.')
    if (binary && values.some((v, i) => i > 0 && values[i - 1] > v))
      return fail('Tìm kiếm nhị phân cần mảng tăng dần. Hãy sắp xếp dữ liệu trước.')
    if (binary && !/^[1-9]\d?$/.test(target)) return fail('Giá trị cần tìm phải là số nguyên từ 1 đến 99.')
    return { steps: simulate(type, values, Number(target)), error: '' }
  }, [binary, raw, target, type])

  function change(next: Algorithm) {
    setType(next)
    setRaw(algorithms[next].sample)
    setTarget('63')
  }
  function randomize() {
    const values = Array.from({ length: 8 }, () => Math.floor(10 + 90 * Math.random()))
    if (binary) {
      values.sort((a, b) => a - b)
      setTarget(String(values[5]))
    }
    setRaw(values.join(' '))
  }
  return <div className="vz-stack" hidden={!active}>
    <div className="card vz-options">
      <label className="field">Thuật toán
        <select value={type} onChange={e => change(e.target.value as Algorithm)}>
          {Object.entries(algorithms).map(([key, item]) => <option value={key} key={key}>{item.name}</option>)}
        </select>
      </label>
      <label className="field vz-grow">Mảng đầu vào · tối đa 14 số từ 1 đến 99
        <input value={raw} maxLength={90} onChange={e => setRaw(e.target.value)} placeholder="Ví dụ 8 2 6 4" />
      </label>
      {binary && <label className="field vz-target">Cần tìm
        <input inputMode="numeric" maxLength={2} value={target} onChange={e => setTarget(e.target.value)} />
      </label>}
      <div className="row">
        <button className="btn" onClick={randomize}><Shuffle /> Ngẫu nhiên</button>
        <button className="btn vz-icon" aria-label="Đặt lại dữ liệu mẫu" title="Đặt lại dữ liệu mẫu"
          onClick={() => change(type)}><RotateCcw /></button>
      </div>
    </div>
    {error && <div role="alert" className="error">{error}</div>}
    {!error && <Scene active={active} key={`${type}:${raw}:${target}`} type={type} steps={steps} />}
  </div>
}

type Frame = { id: number; name: string; vars: Record<string, Value> }
type Snapshot = {
  frames: Frame[]; heap: Record<string, Value[]>; output: string; read: number; result?: Value
}
type Trace = {
  schema: string; id: string; owner: number; status: 'complete' | 'error' | 'partial'
  manifest: { runtime: string; input: string; code: string }
  events: (Visit & { before: number; after: number; kind: string; frame: number; accesses?: Access })[]
  lines: number[]; states: Snapshot[]
  error: null | { message: string; line: number; column: number; kind: 'limit' | 'runtime' | 'syntax' | 'unsupported' }
}
const errorNames = { limit: 'Chạm giới hạn', runtime: 'Lỗi thực thi', syntax: 'Lỗi cú pháp', unsupported: 'Chưa hỗ trợ' }

function compatible(data: Trace, owner: number, code: string, runtime: string) {
  const size = code.split('\n').length
  return data.schema === 'ktdoj.trace.1' && data.manifest?.runtime === runtime && data.owner === owner &&
    typeof data.id === 'string' && Array.isArray(data.lines) && Array.isArray(data.events) &&
    Array.isArray(data.states) && data.states.length === data.events.length + 1 && data.events.length <= 500 &&
    (data.status === 'complete' ? !data.error && data.events.length > 0 :
      ['error', 'partial'].includes(data.status) && typeof data.error?.message === 'string') &&
    data.events.every((e, i) => e.before === i && e.after === i + 1 && data.lines.includes(e.line)
      && e.line >= 1 && e.line <= size && typeof e.first === 'boolean') &&
    data.states.every(s => Array.isArray(s?.frames) && s.frames.length && s.heap && typeof s.output === 'string'
      && s.frames.every(f => f.vars && typeof f.name === 'string') && Object.values(s.heap).every(Array.isArray))
}

function show(value?: Value) {
  if (value === undefined) return '—'
  if (value === null) return 'None'
  if (typeof value === 'object') return `→ #${value.ref}`
  if (typeof value === 'boolean') return value ? 'True' : 'False'
  return JSON.stringify(value)
}

function Message({ data }: { data: Trace }) {
  const error = data.error
  if (!error) return null
  return <div className="vz-error" role="alert">
    <strong>{data.status === 'partial' ? 'Bản ghi không đầy đủ' : errorNames[error.kind]} · Dòng {error.line}</strong>
    <div>{error.message} {data.events.length > 0 && `Chỉ phát lại ${data.events.length} bước đã ghi.`}</div>
  </div>
}

function Memory({ before, after, returned, accesses, python }: {
  before: Snapshot; after: Snapshot; returned: boolean; accesses?: Access; python: boolean
}) {
  const display = (value?: Value) => !python && value === null ? '—' : show(value)
  const [prior, setPrior] = useState(false)
  const [selection, setSelection] = useState<number | null>(null)
  const state = prior ? before : after
  const frames = state.frames
  const frame = frames.find(f => f.id === selection) ?? frames[frames.length - 1]
  const previous = before.frames.find(f => f.id === frame.id)
  const next = after.frames.find(f => f.id === frame.id)
  const names = Array.from(new Set([...Object.keys(previous?.vars ?? {}), ...Object.keys(next?.vars ?? {})]))
  const objects = Object.entries(state.heap)
  return <div className="card vz-memory">
    <div className="vz-between">
      <h3>Trạng thái</h3>
      <div className="vz-switch">
        <button aria-pressed={prior} onClick={() => setPrior(true)}>Trước bước</button>
        <button aria-pressed={!prior} onClick={() => setPrior(false)}>Sau bước</button>
      </div>
    </div>
    {!!objects.length && <>
      <div className="vz-between">
        <h4>Mảng · {objects.length}</h4>
        <div className="memory-key"><span>Đọc</span><span>Ghi / thay đổi</span></div>
      </div>
      {objects.map(([id, values]) => {
        const aliases = frames.slice().reverse().flatMap(f => Object.entries(f.vars)
          .filter(([, v]) => v && typeof v === 'object' && v.ref === Number(id))
          .map(([k]) => f.id === frame.id ? k : f.name + '#' + f.id + '.' + k))
        return <ArrayMemory key={id} id={id} aliases={aliases} values={values} format={display}
          previous={before.heap[id]} next={after.heap[id]} accesses={accesses} />
      })}
      <div className="vz-hint">Các tên cùng mã # tham chiếu đến cùng một mảng.</div>
    </>}
    <h4><Layers /> Ngăn xếp lời gọi · {frames.length}</h4>
    <div className="vz-frames">
      {frames.map(f => <button key={f.id} aria-pressed={frame === f}
        onClick={() => setSelection(selection === f.id ? null : f.id)}>
        {f.name} <small>#{f.id}</small>
      </button>)}
    </div>
    <div className="vz-hint">{selection !== null && selection === frame.id
      ? 'Đã ghim phạm vi. Chọn lại để theo dõi đỉnh ngăn xếp.' : 'Đang theo dõi đỉnh ngăn xếp. Chọn khung để xem biến.'}</div>
    {returned && !prior && <div className="vz-result">Giá trị trả về <code>{show(after.result ?? null)}</code></div>}
    <div className="vz-vars">
      <div><b>Biến</b><b>Trước</b><b>Sau</b></div>
      {!names.length && <p className="muted">Khung này chưa có biến.</p>}
      {names.map(name => {
        const a = display(previous && Object.hasOwn(previous.vars, name) ? previous.vars[name] : undefined)
        const b = display(next && Object.hasOwn(next.vars, name) ? next.vars[name] : undefined)
        return <div key={name} className={a !== b ? 'vz-changed' : ''}>
          <code>{name}</code><code>{a}</code><code>{b}</code>
        </div>
      })}
    </div>
    {(!previous || !next) && <div className="vz-hint">{!previous ? 'Khung vừa được tạo.' : 'Khung rời phạm vi sau bước này.'}</div>}
    <div className="vz-hint">Dấu — chỉ giá trị chưa khởi tạo hoặc ngoài phạm vi.</div>
    <div className="vz-between"><h4><Terminal /> Đầu ra</h4><small>Đã đọc {state.read} dòng</small></div>
    <pre className="vz-output">{state.output || 'Chưa có đầu ra.'}</pre>
  </div>
}

function Replay({ data, code, input, edit, active }: { data: Trace; code: string; input: string; edit: () => void; active: boolean }) {
  const p = usePlayback(data.events, active)
  const event = data.events[p.at]
  return <div className="vz-stack">
    <div className="vz-between">
      <div className="row">
        <span className="muted">{languages.find(item => item.runtime === data.manifest.runtime)?.label}</span>
      </div>
      <button className="btn" onClick={edit}><Pencil /> Sửa mã và đầu vào</button>
    </div>
    <Message data={data} />
    <div className="vz-replay">
      <div className="card vz-code">
        <Source player={p} code={code} lines={data.lines} />
        <div className="vz-event"><ArrowRight />{event.label}</div>
        <Controls player={p} />
        <details><summary>Đầu vào của phiên</summary><pre className="vz-input">{input || 'Không có đầu vào.'}</pre></details>
      </div>
      <Memory accesses={event.accesses} python={data.manifest.runtime === 'python-mini-1'} before={data.states[event.before]} after={data.states[event.after]} returned={event.kind === 'return'} />
    </div>
  </div>
}

type StudioProps = Pick<PageProps, 'user' | 'requireLogin'> & { active: boolean }
function Studio({ user, requireLogin, active }: StudioProps) {
  const [sample, setSample] = useState(() => {
    try {
      const choice = sessionStorage.getItem('ktdoj-visualize-language')
      return Math.max(0, samples.findIndex(s => s.language.runtime === choice))
    } catch { return 0 }
  })
  const selected = useRef(new Map<string, number>())
  const [drafts, setDrafts] = useState(samples)
  const [record, setRecord] = useState<Trace>()
  const [busy, setBusy] = useState(false)
  const [failure, setFailure] = useState('')
  const { code, input, language } = drafts[sample]
  const { runtime, extensions } = language
  function choose(index: number) {
    if (busy) return
    clear()
    selected.current.set(runtime, sample)
    setSample(index)
    try { sessionStorage.setItem('ktdoj-visualize-language', samples[index].language.runtime) }
    catch { /* Optional language preference */ }
  }
  const dirty = drafts.some((v, i) => v.code !== samples[i].code || v.input !== samples[i].input)
  useEffect(() => {
    if (!dirty) return
    const warn = (e: BeforeUnloadEvent) => { e.preventDefault(); e.returnValue = true }
    window.addEventListener('beforeunload', warn)
    return () => window.removeEventListener('beforeunload', warn)
  }, [dirty])
  function clear() {
    setRecord(undefined)
    setFailure('')
  }
  function update(change: { code?: string; input?: string }) {
    if (busy) return
    clear()
    setDrafts(all => all.map((item, i) => sample === i ? { ...item, ...change } : item))
  }
  async function run() {
    if (!user) {
      try { sessionStorage.setItem('ktdoj-visualize-login', '1') } catch { /* Storage may be disabled. */ }
      return requireLogin()
    }
    if (busy) return
    clear()
    setBusy(true)
    try {
      const result = await api<Trace>('visualization/trace', { code, input, runtime })
      if (!compatible(result, user.id, code, runtime)) throw new Error('Bản ghi thiếu dữ liệu hoặc sai phiên bản. Hãy tạo lại.')
      setRecord(result)
    } catch (error) {
      setFailure((error as Error).message || 'Chưa tạo được bản ghi. Vui lòng thử lại.')
    } finally {
      setBusy(false)
    }
  }
  if (record && record.events.length) return <div hidden={!active}>
    <Replay key={record.id} active={active} data={record} code={code} input={input} edit={clear} />
  </div>
  if (!active) return null
  return <div className="vz-editor">
    <div className="card">
      <div className="vz-between">
        <div className="vz-switch" role="group" aria-label="Ngôn ngữ trực quan hóa">
          {languages.map(lang => <button key={lang.runtime} disabled={busy}
            aria-pressed={runtime === lang.runtime}
            onClick={() => {
              if (lang !== language) choose(selected.current.get(lang.runtime) ?? samples.findIndex(s => s.language === lang))
            }}>{lang.label}</button>)}
        </div>
        <select aria-label="Thư viện mã mẫu" value={sample} disabled={busy}
          onChange={e => choose(Number(e.target.value))}>
          {samples.map((entry, i) => entry.language === language &&
            <option key={entry.name} value={i}>{entry.name}</option>)}
        </select>
      </div>
      <div className="vz-editor-box">
        <CodeMirror key={sample} aria-label={'Mã nguồn ' + language.label} value={code} extensions={extensions}
          minHeight="280px" maxHeight="500px" editable={!!user && !busy}
          basicSetup={{ foldGutter: false, autocompletion: false }} onChange={value => update({ code: value })} />
      </div>
      <div className="vz-between">
        <span className="vz-hint">{code.length} / 4.096 ký tự · tối đa 160 dòng</span>
        {user && <button className="btn" disabled={busy} onClick={() => update(samples[sample])}><RotateCcw /> Mã mẫu</button>}
      </div>
    </div>
    <div className="card vz-run">
      <label className="field">Đầu vào
        <textarea value={input} rows={4} readOnly={!user || busy} placeholder={language.label === 'Python' ? 'Mỗi lần đọc dùng một dòng' : 'Các số nguyên cách nhau bằng khoảng trắng'}
          maxLength={1024} onChange={e => update({ input: e.target.value })} />
      </label>
      {record && <Message data={record} />}
      {failure && <div role="alert" className="error">{failure}</div>}
      {code.length > 4096 && <div className="error">Mã nguồn dài quá 4.096 ký tự.</div>}
      <button className="btn primary" onClick={run} disabled={busy || !code.trim() || code.length > 4096}>
        <Play />{busy ? 'Đang tạo bản ghi…' : user ? 'Tạo bản ghi' : 'Đăng nhập để viết và chạy mã'}
      </button>
      <details className="vz-note">
        <summary>Cú pháp và giới hạn {language.label}</summary>
        <p>{language.input}</p>
        <p>{language.help}</p>
        {language.label !== 'Python' && <p>Dùng #define cho kiểu, hằng số hoặc macro có tham số. Viết mỗi định nghĩa và mỗi lần gọi trên một dòng.</p>}
        <p>Tối đa 500 bước, 20 khung gọi, 64 ô mỗi mảng, 1.024 ký tự đầu vào và 2.048 ký tự đầu ra.</p>
      </details>
    </div>
  </div>
}

export default function Visualize({ user, requireLogin, parts }: PageProps) {
  const [quick,setQuick]=useState(false)
  const [custom, setCustom] = useState(() => {
    try { return !!user && sessionStorage.getItem('ktdoj-visualize-login') === '1' }
    catch { return false }
  })
  useEffect(() => {
    if (user || !custom) {
      try { sessionStorage.removeItem('ktdoj-visualize-login') } catch { /* Optional preference. */ }
    }
  }, [user, custom])
  return <div className="vz-lab vz-stack">
    <div className="page-head">
      <div>
        <h1>Trực quan hóa</h1>
      </div>
      <div className="vz-switch" role="group" aria-label="Chế độ trực quan hóa">
        <button aria-pressed={!custom&&!quick} onClick={()=>{setQuick(false);setCustom(false)}}><BarChart3 /> Thuật toán</button>
        <button aria-pressed={!custom&&quick} onClick={()=>{setQuick(true);setCustom(false)}}><Layers /> Mô phỏng nhanh</button>
        <button aria-pressed={custom} onClick={() => setCustom(true)}><Code2 /> Mã của bạn</button>
      </div>
    </div>
    {!custom&&!quick&&<Library slug={parts[1]||'bubble-sort'}/>}
    <Demo active={!custom&&quick} />
    <Studio key={user?.id ?? 'guest'} user={user} requireLogin={requireLogin} active={custom} />
  </div>
}
