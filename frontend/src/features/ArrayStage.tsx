import {Button as UiButton} from '@/components/ui/button'
import { useLayoutEffect, useRef, useState, type CSSProperties, type KeyboardEvent } from 'react'
import {
  ArrowLeftRight, ChartColumn, Check, ChevronLeft, ChevronRight, Columns3,
  Layers, MousePointer2, X,
} from 'lucide-react'
import './ArrayStage.css'

type Algorithm = 'bubble' | 'selection' | 'binary' | 'stack'
type Item = { id: number; value: number }
type Step = {
  bars: Item[]
  fixed: number[]
  faded: number[]
  focus: Record<number, string>
  tray: Item[]
}
type Props = { type: Algorithm; steps: Step[]; at: number }

function describe(type: Algorithm, step: Step, previous?: Step) {
  const { bars, focus, fixed, faded } = step
  const positions = bars.map((_, i) => i)
  const active = positions.filter(i => focus[i])
  const changed = positions.filter(i => previous && previous.bars[i]?.id !== bars[i].id)
  const live = positions.filter(i => !faded.includes(i))
  const pointers = positions.map(i => focus[i] || '')
  const middle = active.find(i => focus[i] === 'M')
  const scan = active.find(i => focus[i] === 'j')
  const minimum = active.find(i => focus[i] === 'm')
  const stack = type === 'stack'
  const binary = type === 'binary'

  // Keep the two search boundaries visible when the simulator marks only M.
  if (binary && !fixed.length && live.length) {
    const left = live[0]
    const right = live[live.length - 1]
    for (const i of live) {
      pointers[i] = [i === left && 'L', i === middle && 'M', i === right && 'R'].filter(Boolean).join('·')
    }
  }
  if (stack) {
    for (const i of active) {
      pointers[i] = focus[i] === '↑' ? 'Đẩy' : step.fixed.length || faded.includes(i) ? 'Ghi' : 'Đọc'
    }
  }
  const cells = bars.map((item, i) => {
    const pointer = pointers[i]
    const state = changed.includes(i) ? 'changed' : fixed.includes(i) ? 'fixed'
      : pointer ? 'focus' : faded.includes(i) ? 'faded' : 'base'
    return { ...item, state, pointer } as const
  })
  const names = {
    base: binary ? 'Còn xét' : 'Chưa cố định',
    focus: binary ? 'Biên / giữa' : 'Đang xét',
    changed: stack ? 'Vừa ghi' : 'Vừa đổi chỗ',
    fixed: binary ? 'Tìm thấy' : stack ? 'Đã ghi' : 'Đúng vị trí',
    faded: binary ? 'Đã loại' : 'Đã đọc',
  }
  const targets = changed.length ? changed : active.length ? active
    : fixed.filter(i => !previous?.fixed.includes(i))
  const primary = middle ?? scan ?? targets[0] ?? (binary ? live[0] : undefined)
  const valueAt = (i: number) => `a[${i}] = ${bars[i].value}`
  const info = () => {
    if (changed.length && previous) {
      return changed.map(i => `a[${i}]  ${previous.bars[i].value} → ${bars[i].value}`).join('   ·   ')
    }
    if (binary) {
      if (fixed.length) return valueAt(fixed[0])
      if (!live.length) return 'Khoảng tìm kiếm rỗng'
      const bounds = `L = ${live[0]}   ·   R = ${live[live.length - 1]}`
      return middle === undefined ? bounds : `${bounds}   ·   M = ${middle}`
    }
    if (stack && active.length) return valueAt(active[0])
    if (type === 'selection' && minimum !== undefined) {
      const best = `Nhỏ nhất tạm thời  ${bars[minimum].value}`
      return scan === undefined ? best : `${best}   ·   Xét ${bars[scan].value}`
    }
    if (active.length === 2) return active.map(valueAt).join('   ·   ')
    if (active.length) return valueAt(active[0])
    if (fixed.length === bars.length) return 'Đã cố định tất cả các ô'
    if (fixed.length) return `Đã cố định ${fixed.length} / ${bars.length} ô`
    return ''
  }
  return { cells, names, primary, targets, info: info() }
}

function StackTray({ items }: { items: Item[] }) {
  return <div className="karr-tray" role="group" aria-label="Ngăn xếp từ đáy đến đỉnh">
    <div className="karr-tray-head">
      <span><Layers size={15} /> Ngăn xếp S</span>
      <span>{items.length ? `Đỉnh = ${items[items.length - 1].value}` : 'Rỗng'}</span>
    </div>
    <div className="karr-tray-row">
      {items.length > 0 && <small>Đáy</small>}
      {items.map(({ id, value }) => <b key={id}>{value}</b>)}
      {items.length > 0 && <small>Đỉnh</small>}
    </div>
  </div>
}

function useArrayScroll(count: number, primary: number | undefined, targets: number[], at: number) {
  const viewport = useRef<HTMLDivElement>(null)
  const rail = useRef<HTMLDivElement>(null)
  const [edges, setEdges] = useState({ left: false, right: false })
  const start = targets.length ? Math.min(...targets) : primary
  const end = targets.length ? Math.max(...targets) : primary

  useLayoutEffect(() => {
    const box = viewport.current
    const track = rail.current
    if (!box || !track) return
    const measure = () => {
      const left = box.scrollLeft > 1
      const right = box.scrollLeft + box.clientWidth < box.scrollWidth - 1
      setEdges(old => old.left === left && old.right === right ? old : { left, right })
    }
    const follow = () => {
      const width = box.clientWidth
      if (!width || !count) return
      // Fit whole cells even when the last column is in view.
      const visible = Math.max(1, Math.floor(width / 50))
      track.style.setProperty('--karr-slot', (width / visible) + 'px')
      const slot = track.offsetWidth / count
      if (at === 0) box.scrollLeft = 0
      else if (primary !== undefined && start !== undefined && end !== undefined && width < track.offsetWidth) {
        // Keep both operands in view when possible. Otherwise follow the scanning pointer.
        const fits = (end - start + 1) * slot <= width
        const first = fits ? start : primary
        const last = fits ? end : primary
        if (first * slot < box.scrollLeft - 1 || (last + 1) * slot > box.scrollLeft + width + 1) {
          box.scrollLeft = Math.round((first + last + 1 - visible) / 2) * slot
        }
      }
      measure()
    }
    follow()
    const resize = new ResizeObserver(follow)
    resize.observe(box)
    resize.observe(track)
    box.addEventListener('scroll', measure, { passive: true })
    return () => {
      resize.disconnect()
      box.removeEventListener('scroll', measure)
    }
  }, [count, at, primary, start, end])

  function page(direction: number) {
    const box = viewport.current
    if (box && rail.current) {
      const slot = rail.current.offsetWidth / count
      const pageSize = Math.max(1, Math.round(box.clientWidth / slot) - 1)
      box.scrollLeft = (Math.round(box.scrollLeft / slot) + direction * pageSize) * slot
    }
  }
  return { viewport, rail, edges, page }
}

export default function ArrayStage({ type, steps, at }: Props) {
  const [chart, setChart] = useState(true)
  const [pin, setPin] = useState<number | null>(null)
  const step = steps[at]
  const { cells, names, primary, targets, info } = describe(type, step, steps[at - 1])
  const count = cells.length
  const { viewport, rail, edges, page } = useArrayScroll(count, primary, targets, at)
  const max = Math.max(1, ...steps[0].bars.map(b => b.value))
  const pinned = pin !== null && cells[pin]
  const sorting = type === 'bubble' || type === 'selection'

  function navigate(event: KeyboardEvent<HTMLButtonElement>, i: number) {
    const jump: Record<string, number> = { ArrowLeft: i - 1, ArrowRight: i + 1, Home: 0, End: count - 1 }
    if (event.key === 'Escape') setPin(null)
    if (!Object.hasOwn(jump, event.key)) return
    event.preventDefault()
    const next = Math.max(0, Math.min(count - 1, jump[event.key]))
    rail.current?.querySelectorAll('button')[next]?.focus()
  }

  return <div className="karr" data-chart={chart}>
    <div className="karr-tools">
      <div className="karr-modes" role="group" aria-label="Kiểu hiển thị mảng">
        <UiButton variant="embedded" size="embedded" type="button" aria-pressed={chart} onClick={() => setChart(true)}>
          <ChartColumn /> Cột và ô
        </UiButton>
        <UiButton variant="embedded" size="embedded" type="button" aria-pressed={!chart} onClick={() => setChart(false)}>
          <Columns3 /> Chỉ ô
        </UiButton>
      </div>
      {(edges.left || edges.right) && <div className="karr-scroll">
        <UiButton variant="embedded" size="embedded" type="button" disabled={!edges.left} aria-label="Cuộn mảng sang trái" onClick={() => page(-1)}><ChevronLeft /></UiButton>
        <UiButton variant="embedded" size="embedded" type="button" disabled={!edges.right} aria-label="Cuộn mảng sang phải" onClick={() => page(1)}><ChevronRight /></UiButton>
      </div>}
      <div className="karr-info">
        {pinned ? <UiButton variant="embedded" size="embedded" type="button" title="Bỏ ghim ô" onClick={() => setPin(null)}>
          a[{pin}] = {pinned.value} · {names[pinned.state]} <X />
        </UiButton> : info || <span><MousePointer2 size={14} /> Chọn ô để theo dõi giá trị</span>}
      </div>
    </div>
    <div className="karr-board">
      <div className="karr-captions" aria-hidden="true"><span>Giá trị</span><span>Chỉ số</span></div>
      <div className="karr-window" ref={viewport} role="group" aria-label={`Mảng a, ${count} phần tử`}>
        <div ref={rail} className="karr-rail" style={{ '--karr-count': count } as CSSProperties}>
          {/* Item identity moves horizontally. Index buttons and pointers stay in place. */}
          <div className="karr-values" aria-hidden="true">
            {cells.map(({ id, value, state }, i) => (
              <div className="karr-piece" key={id} data-state={state}
                style={{ transform: `translateX(${i * 100}%)` }}>
                {chart && <div className="karr-bar"><i style={{ height: `${value / max * 100}%` }} /></div>}
                <b>{value}</b>
              </div>
            ))}
          </div>
          {cells.map(({ value, state, pointer }, i) => {
            const label = `a[${i}] = ${value} · ${names[state]}${pointer ? ' · ' + pointer : ''}`
            return <UiButton variant="embedded" size="embedded" type="button" key={i} className="karr-index" data-state={state}
              aria-label={label} aria-pressed={pin === i} title={label}
              onKeyDown={e => navigate(e, i)} onClick={() => setPin(pin === i ? null : i)}>
              <span className="karr-number">{i}</span>
              <span className="karr-pointer">
                {state === 'changed' ? (sorting ? <><ArrowLeftRight />{pointer}</> : 'Ghi') :
                  pointer || (state === 'fixed' ? <Check /> : state === 'faded' ? '–' : null)}
              </span>
            </UiButton>
          })}
        </div>
      </div>
    </div>
    {type === 'stack' && <StackTray items={step.tray} />}
    <div className="karr-key" aria-label="Chú thích">
      <span data-state="base"><i />{names.base}</span>
      <span data-state="focus"><i />{names.focus}</span>
      {type !== 'binary' && <span data-state="changed"><i>{sorting ? <ArrowLeftRight /> : '↓'}</i>{names.changed}</span>}
      {!sorting && <span data-state="faded"><i>–</i>{names.faded}</span>}
      <span data-state="fixed"><i><Check /></i>{names.fixed}</span>
    </div>
  </div>
}
