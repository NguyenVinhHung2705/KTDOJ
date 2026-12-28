import {Modal} from '@/components/Modal'
import {Button as UiButton} from '@/components/ui/button'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import { useEffect, useImperativeHandle, useLayoutEffect, useRef, useState, type ReactNode, type Ref, type PointerEvent } from 'react'
import { createPortal } from 'react-dom'
import ChallengeClock from './ChallengeClock'
import {
  ArrowDown, ArrowUp, Check, ChevronDown, Code2, FileText, History, LayoutPanelLeft, Lightbulb,
  ListChecks, Maximize2, MessagesSquare, Minimize2, NotebookText, RotateCcw, Terminal, X,
} from 'lucide-react'
import './SolveLayout.css'

const tabs = {
  statement: ['Đề bài', FileText], code: ['Mã nguồn', Code2], input: ['Dữ liệu thử', ListChecks],
  result: ['Kết quả', Terminal], hint: ['Gợi ý', Lightbulb], solution: ['Lời giải', NotebookText],
  discussion: ['Thảo luận', MessagesSquare], history: ['Bài nộp', History],
} as const
type Tab = keyof typeof tabs
type Shape = 'left' | 'right' | 'bottom'
type Layout = { shape: Shape; groups: Tab[][]; x: number; y: number }
export type Desk = { open: (tab: Tab) => void }
type Props = {
  ref: Ref<Desk>
  storageKey: string
  clockScope: string
  title: ReactNode
  actions: ReactNode
  status: ReactNode
  panels: Partial<Record<Tab, ReactNode>>
}
const shapes = {left: 'Đề bên trái', right: 'Đề bên phải', bottom: 'Khung dưới rộng'}
const names = {
  left: ['Trái', 'Trên phải', 'Dưới phải'],
  right: ['Phải', 'Trên trái', 'Dưới trái'],
  bottom: ['Trên trái', 'Trên phải', 'Dưới'],
}
const area = ['a','b','c']
const clamp = (n:number, low:number, high:number) => Math.max(low, Math.min(n,high))
const mobileQuery = '(max-width: 799px)'
const grip = 9

function defaults(allowed: Tab[], shape: Shape = 'left'): Layout {
  const reading: Tab[] = ['statement','hint','solution','discussion','history']
  return {shape, x: shape === 'right' ? 53 : 47, y: 51,
    groups: [reading.filter(id => allowed.includes(id)), ['code'], ['input','result']]}
}

function restore(key: string, allowed: Tab[]): Layout {
  try {
    const value = JSON.parse(localStorage.getItem(key) || 'null')
    const groups = value?.groups
    if (typeof value?.shape === 'string' && Object.hasOwn(shapes, value.shape)
      && Array.isArray(groups) && groups.length === 3 && groups.every(g => Array.isArray(g) && g.length)
      && [value.x,value.y].every(n => Number.isFinite(n) && n > 0 && n < 100)) {
      const all = groups.flat()
      if (all.length === allowed.length && allowed.every(id => all.includes(id))) return value
    }
  } catch { /* A new, readable layout is always available. */ }
  return defaults(allowed)
}

function Divider({axis, value, min, max, change}:{
  axis:'x'|'y'; value:number; min:number; max:number; change:(n:number, commit:boolean)=>void
}) {
  const drag = useRef<{id:number; start:number; value:number; span:number} | null>(null)
  const x = axis === 'x'
  const coord = (e:PointerEvent) => x ? e.clientX : e.clientY
  const label = x ? 'Độ rộng cột trái' : 'Chiều cao hàng trên'
  const move = (e:PointerEvent, commit:boolean) => {
    const d = drag.current
    if (!d || d.id !== e.pointerId) return
    if (commit) drag.current = null
    change(clamp(d.value + (coord(e) - d.start) * 100 / d.span, min, max), commit)
  }
  const cancel = () => {
    if (drag.current) {
      change(drag.current.value, false)
      drag.current = null
    }
  }
  return <div role="separator" tabIndex={0} className={'sd-grip sd-'+axis}
    aria-orientation={x?'vertical':'horizontal'} aria-label={label} title={label + ' · Kéo hoặc dùng phím mũi tên'}
    aria-valuenow={Math.round(value)} aria-valuemin={Math.round(min)} aria-valuemax={Math.round(max)}
    onPointerDown={e=>{
      if(e.button !== 0 || !e.isPrimary || drag.current)return
      const parent = e.currentTarget.parentElement!
      e.currentTarget.focus({preventScroll:true})
      e.currentTarget.setPointerCapture(e.pointerId)
      drag.current = {id:e.pointerId, start:coord(e), value, span:(x?parent.clientWidth:parent.clientHeight)-grip}
    }}
    onPointerMove={e=>move(e,false)} onPointerUp={e=>move(e,true)}
    onLostPointerCapture={cancel} onPointerCancel={cancel}
    onKeyDown={e=>{
      if(e.key==='Escape'){ cancel(); return }
      const n = e.key === 'Home' ? min : e.key === 'End' ? max
        : e.key === (x?'ArrowLeft':'ArrowUp') ? value-3 : e.key === (x?'ArrowRight':'ArrowDown') ? value+3 : null
      if(n===null || drag.current)return
      e.preventDefault()
      change(clamp(n,min,max),true)
    }} />
}

export default function SolveLayout({ref, storageKey, clockScope, title, actions, status, panels}: Props) {
  const allowed = (Object.keys(tabs) as Tab[]).filter(id=>Object.hasOwn(panels,id))
  const [layout,setLayout] = useState(()=>restore(storageKey, allowed))
  const {groups,shape} = layout
  const [selected,select] = useState<Tab[]>(()=>groups.map(g=>
    (['statement','code','input'] as Tab[]).find(id=>g.includes(id)) ?? g[0]))
  const [current,focusTab] = useState<Tab>('statement')
  const [visited,visit] = useState<Tab[]>(selected)
  const [zoom,expand] = useState<number|null>(null)
  const [small,compact] = useState(()=>matchMedia(mobileQuery).matches)
  const [size,measure] = useState([960,650])
  const [warning,warn] = useState(false)
  const [fileHint,setFileHint] = useState(false)
  const [moving,drag] = useState<Tab|null>(null)
  const [target,highlight] = useState<Tab|null>(null)
  const board = useRef<HTMLDivElement>(null)
  const [configOpen,openConfig]=useState(false)
  const position = (id:Tab) => groups.findIndex(g=>g.includes(id))
  const single = small || zoom !== null
  const visible = small ? [current] : zoom !== null ? [selected[zoom]] : selected
  useEffect(()=>{
    if(selected.some(id=>!visited.includes(id)))visit([...new Set([...visited,...selected])])
  },[selected,visited])
  const xmin = Math.min(48, 30000 / Math.max(size[0]-grip,1))
  const ymin = Math.min(48, 19500 / Math.max(size[1]-grip,1))
  const ymax = Math.max(52, 100 - 17400 / Math.max(size[1]-grip,1))
  const x = clamp(layout.x,xmin,100-xmin), y = clamp(layout.y,ymin,ymax)

  useLayoutEffect(()=>{
    const element = board.current!
    const observer = new ResizeObserver(()=>measure([element.clientWidth,element.clientHeight]))
    observer.observe(element)
    const media = matchMedia(mobileQuery)
    const resize = ()=>{compact(media.matches);expand(null);drag(null);highlight(null)}
    media.addEventListener('change',resize)
    return ()=>{observer.disconnect();media.removeEventListener('change',resize)}
  },[])
  useEffect(()=>{
    function escape(e: KeyboardEvent){
      if(e.key==='Escape' && !e.defaultPrevented && !document.querySelector('dialog[open],[role=dialog],[role=alertdialog]')){
        expand(null); drag(null); highlight(null)
      }
    }
    window.addEventListener('keydown',escape)
    return ()=>window.removeEventListener('keydown',escape)
  },[])
  useLayoutEffect(()=>{
    for (const el of board.current!.querySelectorAll<HTMLElement>('[role=tab][aria-selected=true]')){
      const parent = el.parentElement!
      if(el.offsetLeft < parent.scrollLeft) parent.scrollLeft = el.offsetLeft
      else if(el.offsetLeft + el.offsetWidth > parent.scrollLeft + parent.clientWidth - (small?16:0))
        parent.scrollLeft = el.offsetLeft + el.offsetWidth - parent.clientWidth + (small?16:0)
    }
  },[selected,small,zoom,current,size,groups])

  function update(next:Layout, commit=true){
    setLayout(next)
    if(!commit)return
    try {localStorage.setItem(storageKey,JSON.stringify(next));warn(false)}
    catch {warn(true)}
  }
  function open(id:Tab){
    const i = position(id)
    if(i<0)return
    focusTab(id)
    select(selected.map((s,k)=>k===i?id:s))
    if(zoom!==null && zoom!==i)expand(null)
  }
  useImperativeHandle(ref,()=>({open}))
  function reset(next:Shape='left'){
    const fresh = defaults(allowed,next)
    update(fresh)
    select(fresh.groups.map(g=>g[0]))
    focusTab('statement')
    expand(null)
  }
  function transfer(id:Tab, destination:Tab){
    drag(null);highlight(null)
    if(id===destination)return
    const from=position(id), to=position(destination)
    if(from<0 || to<0)return
    const next = groups.map(g=>g.slice())
    const active = selected.slice()
    const a = next[from].indexOf(id), b = next[to].indexOf(destination)
    // Keep one tab in every pane. Moving its last tab swaps it with the target.
    if(from!==to && next[from].length===1){
      next[from][0]=destination
      next[to][b]=id
      active[from]=destination
    } else {
      next[from].splice(a,1)
      next[to].splice(b,0,id)
      if(active[from]===id)active[from]=next[from][0]
    }
    active[to]=id
    select(active); focusTab(id)
    update({...layout,groups:next})
  }
  const bar = (group:Tab[], index:number) => {
    const active = small ? current : selected[index]
    const label = small ? 'Giải bài' : names[shape][index]
    return <div key={index} className="sd-bar" style={{gridArea:single?'a':area[index]}}
      onDragOver={e=>{if(moving){e.preventDefault();highlight(active)}}}
      onDrop={e=>{if(moving){e.preventDefault();transfer(moving,active)}}}>
      <div role="tablist" aria-label={label}>
        {group.map((id,i)=>{
          const [name,Icon]=tabs[id]
          return <UiButton variant="embedded" size="embedded" key={id} id={'sd-tab-'+id} role="tab" aria-selected={id===active}
            aria-controls={'sd-panel-'+id} tabIndex={id===active?0:-1} draggable={!single}
            className={target===id && moving!==id?'sd-drop':''}
            title={single?name:name+' · Kéo để chuyển tab'}
            onDragStart={e=>{
              if(single){e.preventDefault();return}
              e.dataTransfer.effectAllowed='move'
              e.dataTransfer.setData('application/x-ktdoj-tab',id)
              drag(id)
            }}
            onDragOver={e=>{if(moving){e.stopPropagation();e.preventDefault();highlight(id)}}}
            onDrop={e=>{if(moving){e.stopPropagation();e.preventDefault();transfer(moving,id)}}}
            onDragEnd={()=>{drag(null);highlight(null)}}
            onClick={()=>open(id)}
            onKeyDown={e=>{
              const next = e.key==='Home'?0:e.key==='End'?group.length-1:e.key==='ArrowRight'?i+1:e.key==='ArrowLeft'?i-1:null
              if(next===null)return
              e.preventDefault()
              const dest=group[(next+group.length)%group.length]
              open(dest)
              document.getElementById('sd-tab-'+dest)?.focus({preventScroll:true})
            }}><Icon size={16}/>{name}</UiButton>
        })}
      </div>
      <div className="sd-tools">
        {group.length>1 && <label title="Chuyển tab" className="icon"><ChevronDown size={16}/>
          <UiNativeSelect inline value={active} aria-label={'Chuyển tab · '+label} onChange={e=>open(e.target.value as Tab)}>
            {group.map(id=><option key={id} value={id}>{tabs[id][0]}</option>)}
          </UiNativeSelect></label>}
        {!small && <UiButton variant="ghost" size="icon" className="icon" aria-label={zoom===null?'Phóng to '+label:'Khôi phục các khung'}
          title={zoom===null?'Phóng to khung':'Khôi phục (Esc)'}
          onClick={()=>{focusTab(active);expand(zoom===null?index:null)}}>
          {zoom===null?<Maximize2 size={15}/>:<Minimize2 size={15}/>}</UiButton>}
      </div>
    </div>
  }
  const host=document.getElementById('solve-controls')
  const toolbar=<div className="sd-toolbar">
    <div className="sd-title">{title}</div>
    <div className="sd-actions">{actions}</div>
    <div className="sd-extras">
      <ChallengeClock key={clockScope} scope={clockScope}/>
      <UiButton variant="ghost" size="icon" className="icon sd-settings" aria-label="Bố cục" title="Tùy chỉnh bố cục"
        onClick={()=>openConfig(true)}><LayoutPanelLeft size={18}/></UiButton>
    </div>
  </div>
  return <div className="sd-shell">
    {host?createPortal(toolbar,host):toolbar}
    {status}
    {fileHint && <div className="sd-alert" role="status">Hãy đăng nhập và dùng “Mở tệp” trong tab Mã nguồn để nhập tệp.
      <UiButton variant="link" size="default" className="link" onClick={()=>setFileHint(false)}>Đóng</UiButton></div>}
    {warning && <small role="status">Không lưu được bố cục. Các thay đổi vẫn dùng được trong trang này.</small>}
    <div ref={board}
      onDragOverCapture={e=>{if(e.dataTransfer.types.includes('Files'))e.preventDefault()}}
      onDropCapture={e=>{
        if(e.dataTransfer.types.includes('Files')){
          e.preventDefault();e.stopPropagation()
          open('code')
          setFileHint(true)
        }
      }}
      className={'sd-board '+(single?'sd-single':'sd-'+shape)}
      style={single?{}:{gridTemplateColumns:x+'fr '+grip+'px '+(100-x)+'fr',gridTemplateRows:y+'fr '+grip+'px '+(100-y)+'fr'}}>
      {small ? bar(allowed,0) : groups.map((g,i)=>zoom===null||zoom===i?bar(g,i):null)}
      {!single && <>
        <Divider axis="x" value={x} min={xmin} max={100-xmin} change={(x,save)=>update({...layout,x},save)}/>
        <Divider axis="y" value={y} min={ymin} max={ymax} change={(y,save)=>update({...layout,y},save)}/>
      </>}
      {/* The editor and its undo history stay mounted as tabs move between grid areas. */}
      {allowed.map(id=><section id={'sd-panel-'+id} key={id} role="tabpanel" aria-labelledby={'sd-tab-'+id}
        tabIndex={0} hidden={!visible.includes(id)} className={'sd-panel sd-'+id+(target===id&&moving!==id?' sd-target':'')}
        onDragOverCapture={e=>{
          if(moving){e.preventDefault();e.stopPropagation();highlight(id)}
        }}
        onDropCapture={e=>{
          if(moving){e.preventDefault();e.stopPropagation();transfer(moving,id)}
        }}
        style={{gridArea:single?'a':area[position(id)]}}>
        {(visited.includes(id) || visible.includes(id) || id==='code') && panels[id]}
      </section>)}
    </div>
    {configOpen&&<Modal className="sd-config" close={()=>openConfig(false)} title="Tùy chỉnh bố cục">
      <div className="row between"><h2>Bố cục giải bài</h2>
        <UiButton variant="ghost" size="icon" className="icon" aria-label="Đóng" onClick={()=>openConfig(false)}><X size={18}/></UiButton></div>
      {small && <p>Màn hình hẹp dùng một khung. Các tùy chỉnh bên dưới áp dụng khi trở về màn hình rộng.</p>}
      <div className="sd-presets">{(Object.keys(shapes) as Shape[]).map(key=>
        <UiButton variant="embedded" size="embedded" key={key} aria-pressed={shape===key} onClick={()=>reset(key)}>
          <span className={'sd-map sd-'+key}><i/><i/><i/></span>{shapes[key]}</UiButton>)}</div>
      <p>Chọn mẫu sẽ đặt lại thứ tự và kích thước. Kéo tab sang khung khác hoặc chọn vị trí bên dưới. Tab cuối của khung sẽ đổi chỗ với tab đích.</p>
      <div className="sd-choices">
        {groups.flatMap((g,index)=>g.map((id,i)=><div key={id}>
          <strong>{tabs[id][0]}</strong>
          <UiButton variant="ghost" size="icon" aria-label={'Đưa '+tabs[id][0]+' lên'} className="icon" disabled={i===0} onClick={()=>transfer(id,g[i-1])}><ArrowUp size={14}/></UiButton>
          <UiButton variant="ghost" size="icon" aria-label={'Đưa '+tabs[id][0]+' xuống'} className="icon" disabled={i===g.length-1} onClick={()=>transfer(id,g[i+1])}><ArrowDown size={14}/></UiButton>
          <UiNativeSelect inline aria-label={'Vị trí '+tabs[id][0]} value={index} onChange={e=>{expand(null);transfer(id,selected[Number(e.target.value)])}}>
            {names[shape].map((name,k)=><option key={k} value={k}>{name}</option>)}
          </UiNativeSelect>
        </div>))}
      </div>
      <div className="row between">
        <UiButton variant="link" size="default" className="link" onClick={()=>reset()}><RotateCcw size={15}/>Đặt lại bố cục</UiButton>
        <UiButton variant="default" size="default" className="btn primary" onClick={()=>openConfig(false)}><Check size={16}/>Xong</UiButton>
      </div>
    </Modal>}
  </div>
}
