import { Slider } from '@/components/ui/slider'
import {Button as UiButton} from '@/components/ui/button'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import { useEffect, useRef, useState } from 'react'
import { ChevronLeft, ChevronRight, CircleDot, Pause, Play, RotateCcw, SkipBack, SkipForward } from 'lucide-react'

export type Visit = { line: number; first: boolean; label: string }

// Both players have exactly one cursor. A statement can emit several events
// (enter a function, return to the caller, finish the assignment).
export function usePlayback(events: Visit[], active: boolean, lines?: Map<number,number>) {
  // Let an expanded diagram play its inner steps without moving the source cursor.
  const advanceDiagram = useRef<(() => void) | null>(null)
  const [at, setAt] = useState(0)
  const [speed, setSpeed] = useState(1)
  const [playing, setPlaying] = useState(false)
  const [stops, setStops] = useState<number[]>([])
  const [notice, setNotice] = useState('')
  const last = events.length - 1
  const display = (line:number)=>lines?.get(line) ?? line
  const current = { ...events[at], line:display(events[at].line) }
  const seek = (index: number) => {
    setPlaying(false)
    setAt(Math.max(0, Math.min(index, last)))
    setNotice(index < 0 ? 'Đã ở bước đầu.' : index > last ? 'Đã ở bước cuối.' : '')
  }

  useEffect(() => {
    if (!active) { setPlaying(false); return }
    if (!playing || at === last) return
    const timer = window.setInterval(() => {
      if (advanceDiagram.current) {
        advanceDiagram.current()
        return
      }
      window.clearInterval(timer)
      const next = events[at + 1]
      const pause = next.first && stops.includes(next.line)
      setAt(at + 1)
      if (pause || at + 1 === last) setPlaying(false)
      if (pause) setNotice(`Điểm dừng ở dòng ${display(next.line)}`)
    }, 900 / speed)
    return () => window.clearInterval(timer)
  }, [active, at, events, last, playing, speed, stops])

  const toggle = () => {
    setNotice('')
    if (last === 0) return
    if (at === last) {
      setAt(0)
      if (stops.includes(events[0].line)) {
        setNotice(`Điểm dừng ở dòng ${display(events[0].line)}`)
        return
      }
    }
    setPlaying(!playing)
  }
  const mark = (line: number, valid: boolean) => {
    setPlaying(false)
    if (!valid) return setNotice('Dòng này không có câu lệnh để đặt điểm dừng.')
    const id = lines ? [...lines].find(([,n])=>n===line)?.[0] : line
    if(id===undefined)return
    const found = stops.includes(id)
    setStops(found ? stops.filter(n => n !== id) : [...stops, id])
    const visited = events.some(e => e.line === id && e.first)
    setNotice(found ? `Đã bỏ điểm dừng ở dòng ${line}.` :
      visited ? `Đã đặt điểm dừng ở dòng ${line}.` : 'Đã đặt điểm dừng. Bản ghi chưa đi qua dòng này.')
  }
  return { at, last, current, playing, speed, stops:stops.map(display), notice, setNotice, setSpeed, toggle, seek, mark, advanceDiagram }
}
type Player = ReturnType<typeof usePlayback>

export function Controls({ player: p }: { player: Player }) {
  const title = p.playing ? 'Tạm dừng' : p.at === p.last ? 'Phát lại' : 'Phát'
  return <div className="vz-controls">
    <div className="vz-progress">
      <strong>Bước {p.at + 1} / {p.last + 1}</strong>
      <Slider aria-label="Chọn bước" min={0} max={p.last||1} value={[p.at]}
        aria-valuetext={'Bước '+(p.at+1)+' / '+(p.last+1)}
        disabled={!p.last} onValueChange={([step])=>p.seek(step)}/>
    </div>
    <div className="vz-tools">
      <UiButton variant="outline" size="default" className="btn vz-icon" title="Về đầu" aria-label="Về đầu" onClick={() => p.seek(0)}><SkipBack /></UiButton>
      <UiButton variant="outline" size="default" className="btn vz-icon" title="Bước trước" aria-label="Bước trước" aria-disabled={!p.at}
        onClick={() => p.seek(p.at - 1)}><ChevronLeft /></UiButton>
      <UiButton variant="default" size="default" className="btn primary vz-play" onClick={p.toggle} disabled={!p.last} aria-label={title}>
        {p.playing ? <Pause /> : p.at === p.last ? <RotateCcw /> : <Play />}<span>{title}</span>
      </UiButton>
      <UiButton variant="outline" size="default" className="btn vz-icon" title="Bước tiếp" aria-label="Bước tiếp" aria-disabled={p.at === p.last}
        onClick={() => p.seek(p.at + 1)}><ChevronRight /></UiButton>
      <UiButton variant="outline" size="default" className="btn vz-icon" title="Đến cuối" aria-label="Đến cuối" onClick={() => p.seek(p.last)}><SkipForward /></UiButton>
      <UiNativeSelect inline aria-label="Tốc độ phát" value={p.speed} onChange={e => p.setSpeed(Number(e.target.value))}>
        {[0.5, 1, 1.5, 2, 4].map(speed => <option key={speed} value={speed}>{speed}×</option>)}
      </UiNativeSelect>
    </div>
    {p.notice && <div className="vz-notice" role="status">{p.notice}</div>}
  </div>
}

export function Source({ code, player: p, lines }: { code: string; player: Player; lines?: number[] }) {
  const box = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const area = box.current
    const row = area?.children[p.current.line - 1] as HTMLElement | undefined
    if (!area || !row) return
    if (row.offsetTop < area.scrollTop || row.offsetTop + row.offsetHeight > area.scrollTop + area.clientHeight)
      area.scrollTop = row.offsetTop - area.clientHeight / 3
  }, [p.current.line,code])
  return <div className="vz-source">
    <div className="vz-between">
      <h3>{lines ? 'Mã nguồn' : 'Giả mã'}</h3>
      <span className="vz-pill">Dòng {p.current.line}</span>
    </div>
    <div ref={box} className="vz-lines">
      {code.split('\n').map((part, i) => {
        const line = i + 1
        const marked = p.stops.includes(line)
        return <UiButton variant="option" size="fit" type="button" key={line} aria-pressed={marked}
          aria-current={p.current.line === line ? 'step' : undefined}
          title={marked ? 'Bỏ điểm dừng' : 'Đặt điểm dừng'}
          onClick={() => p.mark(line, !lines || lines.includes(line))}>
          <span>{marked ? '●' : p.current.line === line ? '▸' : ''}</span>
          <small>{line}</small><code>{part || ' '}</code>
        </UiButton>
      })}
    </div>
    <div className="vz-hint"><CircleDot size={15} /> Chọn dòng để đặt hoặc bỏ điểm dừng ({p.stops.length}).</div>
  </div>
}
