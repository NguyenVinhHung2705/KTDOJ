import {Button as UiButton} from '@/components/ui/button'
import { useLayoutEffect, useRef, useState } from 'react'
import { ChartColumn, Columns3, Pin, X } from 'lucide-react'
import './ArrayMemory.css'

export type Value = number | boolean | string | null | { ref: number }
export type Access = Record<string, Record<string, 'read' | 'write'>>

type Props = {
  id: string
  aliases: string[]
  values: Value[]
  previous?: Value[]
  next?: Value[]
  accesses?: Access
  format: (value?: Value) => string
}

export default function ArrayMemory({ id, aliases, values, previous, next, accesses, format }: Props) {
  const [pin, select] = useState<number | null>(null)
  const [chart, setChart] = useState(true)
  const viewport = useRef<HTMLDivElement>(null)
  const name = aliases[0] || 'Mảng #' + id
  const numeric = values.some(v => typeof v === 'number') && values.every(v => v === null || typeof v === 'number')
  const numbers = [...(previous ?? []), ...(next ?? [])].filter((v): v is number => typeof v === 'number')
  const max = Math.max(0, ...numbers)
  const min = Math.min(0, ...numbers)
  const scale = 100 / (max - min || 1)
  const cells = values.map((value, i) => {
    const before = format(previous?.[i])
    const after = format(next?.[i])
    const changed = !!previous && !!next && before !== after
    const mode = changed ? 'write' : accesses?.[id]?.[i]
    return { value, i, before, after, mode, changed }
  })
  const active = cells.filter(c => c.mode)
  const first = active[0]?.i
  const write = active.find(c => c.mode === 'write')?.i
  const last = active.at(-1)?.i
  const pinned = pin !== null && cells[pin]
  const detail = pinned ? [pinned] : active.slice(0, 4)
  const useBars = numeric && chart
  useLayoutEffect(() => {
    const area = viewport.current
    if (!area || first === undefined || area.clientWidth === 0) return
    const item = area.children[first] as HTMLElement
    const end = area.children[last ?? first] as HTMLElement
    const right = end.offsetLeft + end.offsetWidth
    if (item.offsetLeft < area.scrollLeft || right > area.scrollLeft + area.clientWidth) {
      const target = area.children[write ?? first] as HTMLElement
      const center = right - item.offsetLeft <= area.clientWidth
        ? (item.offsetLeft + right) / 2 : target.offsetLeft + target.offsetWidth / 2
      area.scrollLeft = center - area.clientWidth / 2
    }
  }, [first, last, write, values.length, chart])
  return <section className="memory-array" aria-label={'Mảng ' + name}>
    <div className="vz-between">
      <div className="memory-name">
        <strong>{aliases.join(' = ') || name}</strong>
        <small>{aliases.length ? '#' + id + ' · ' : ''}{values.length} ô</small>
      </div>
      {numeric && <UiButton variant="embedded" size="embedded" className="memory-style" onClick={() => setChart(!chart)}>
        {chart ? <Columns3 /> : <ChartColumn />}{chart ? 'Chỉ ô' : 'Cột và ô'}
      </UiButton>}
    </div>
    {values.length ? <div className="memory-window" ref={viewport}>
      {cells.map(({ value, i, mode, before, after, changed }) =>
        <UiButton variant="embedded" size="embedded" key={i} className="memory-slot" type="button" data-mode={mode} aria-pressed={pin === i}
          onClick={() => select(pin === i ? null : i)}
          aria-label={name + '[' + i + '] = ' + format(value) + (changed ? ', ' + before + ' → ' + after : '')}
          title={name + '[' + i + '] · ' + before + ' → ' + after}>
          {useBars && <span className="memory-scale">
            <i style={{ bottom: (-min * scale) + '%' }} />
            {typeof value === 'number' && <span style={{
              height: Math.abs(value) * scale + '%', bottom: (Math.min(value, 0) - min) * scale + '%',
            }} />}
          </span>}
          <strong>{format(value)}</strong>
          <small>[{i}]</small>
        </UiButton>)}
    </div> : <p className="muted">Mảng rỗng</p>}
    <div className="memory-inspector">
      {pinned && <Pin size={14} />}
      {detail.map(cell => <span key={cell.i} data-mode={cell.mode}>
        {name}[{cell.i}] {cell.changed ? cell.before + ' → ' + cell.after : '= ' + format(cell.value)}
      </span>)}
      {!pinned && active.length > 4 && <small>+{active.length - 4} ô</small>}
      {pinned && <UiButton variant="embedded" size="embedded" aria-label="Bỏ ghim ô" onClick={() => select(null)}><X size={15}/></UiButton>}
      {!detail.length && previous && next && next.length < previous.length &&
        <small>Độ dài {previous.length} → {next.length}</small>}
      {!detail.length && values.length > 0 && <small>Chọn một ô để theo dõi giá trị qua từng bước.</small>}
    </div>
  </section>
}
