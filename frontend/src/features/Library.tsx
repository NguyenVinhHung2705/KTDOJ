import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Progress } from '@/components/ui/progress'
import {Button as UiButton} from '@/components/ui/button'
import {Input as UiInput} from '@/components/ui/input'
import { Pending } from '../Feedback'
import { useEffect, useMemo, useRef, useState, type CSSProperties } from 'react'
import { Check, ChevronDown, Copy, ListFilter, RotateCcw, Search, Shuffle } from 'lucide-react'
import { api, useApi } from '../api/client'
import { Controls, Source, usePlayback } from './Playback'
import Diagram from './Diagram'
import './Library.css'

type Entry = { id:number; title:string; en:string; group:string; slug:string }
type Mark = {py:number; cpp:number; tag:string; label:string}
export type Frame = Mark & {vars:Record<string,unknown>; stack:string[]; output:string; done?:boolean}
type Run = {
  py:string; cpp:string; input:number[]; sample:number[]; intro:string; rule:string;
  practice:string[]; time:string; space:string; events:Frame[]; marks:Mark[]; result:string
}
const clean=(s:string)=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').trim()

function Directory({items,entry}:{items:Entry[];entry:Entry}){
  const [term,search]=useState('')
  const [expanded,show]=useState(false)
  const here=useRef<HTMLAnchorElement>(null)
  const filtered=items.filter(x=>clean(x.title+' '+x.en+' '+x.group).includes(clean(term)))
  const groups=Array.from(new Set(filtered.map(x=>x.group)))
  useEffect(()=>{
    const a=here.current
    if(a&&a.offsetParent)a.parentElement!.parentElement!.scrollTop=a.offsetTop-80
  },[entry,expanded])
  return <aside className="lib-nav">
    <UiButton variant="ghost" size="fit" className="lib-toggle" aria-controls="algorithm-directory" aria-expanded={expanded} onClick={()=>show(!expanded)}><ListFilter size={17}/> Danh mục thuật toán ({items.length}) <ChevronDown size={16}/></UiButton>
    <div className="lib-menu" id="algorithm-directory" data-open={expanded}>
      <label><Search size={16}/><UiInput type="search" placeholder="Tìm thuật toán…" aria-label="Tìm thuật toán" value={term} onChange={e=>search(e.target.value)}/></label>
      <nav aria-label="Thuật toán">
        {!groups.length&&<div className="inner stack"><p role="status">Không có kết quả.</p>
          <UiButton variant="outline" size="default" className="btn" onClick={()=>search('')}>Xóa tìm kiếm</UiButton></div>}
        {groups.map(group=>{
          const rows=filtered.filter(x=>x.group===group)
          return <details key={group} open={!!term||group===entry.group}>
            <summary>{group} <small>{rows.length}</small></summary>
            {rows.map(x=><a key={x.id} ref={x===entry?here:null} aria-current={x===entry?'page':undefined}
              href={'#/visualize/'+x.slug} onClick={()=>show(false)}>{x.title}<small>{x.en}</small></a>)}
          </details>
        })}
      </nav>
    </div>
  </aside>
}

function Practice({codes}:{codes:string[]}){
  const {data,error,reload}=useApi<{items:{code:string; title:string}[]}>('problems')
  const rows=data?.items.filter(p=>codes.includes(p.code))
  if(error)return <UiButton variant="link" size="default" className="link" onClick={reload}>Thử tải lại bài tập</UiButton>
  if(!rows)return <>Đang tìm bài tập…</>
  return rows.length?<div className="row">{rows.map(p=><a className="link" href={'#/problem/'+p.code} key={p.code}>{p.title} →</a>)}</div>:<>Chưa có bài tập phù hợp trong kho.</>
}

function Growth({cost}:{cost:string}){
  // Compare growth functions, not elapsed time. Only emphasize exact matches.
  const series:[string,string,(n:number)=>number][]=[
    ['log n','#55657e',Math.log2],['n','#087454',n=>n],
    ['n log n','#9e1a23',n=>n*Math.log2(n)],['n²','#985000',n=>n*n],
  ]
  const matching=series.find(([name])=>cost.replace(/[· ()]/g,'')==='O'+name.replaceAll(' ',''))
  return <>
    <svg viewBox="0 0 370 130" className="lib-growth" role="img" aria-label="So sánh tốc độ tăng của bốn hàm cơ bản từ n bằng 1 đến 8">
      {[0,16,32,48,64].map(k=><g key={k}>
        <path stroke="#eee" d={'M32 '+(102-1.45*k)+'H270'}/><text x="5" y={106-1.45*k}>{k}</text>
      </g>)}
      {Array.from({length:8},(_,i)=><text x={29+i*34} y="120" key={i}>{i+1}</text>)}
      {series.map(([name,color,fn],i)=><g key={name}>
        <polyline stroke={color} fill="none" strokeWidth={matching?.[0]===name?3.5:1.5}
          points={Array.from({length:8},(_,x)=>[32+x*34,102-1.45*fn(x+1)].join(',')).join(' ')}/>
        <text x="284" y={99-26*i} fill={color}>{name}</text>
      </g>)}
      <text x="285" y="120">n</text>
    </svg>
    <small>Đường tham chiếu theo kích thước n{matching?' · Nét đậm tương ứng với thuật toán này.':'.'}</small>
  </>
}

function Cost({run}:{run:Run}){
  const operations=new Map<string,number>()
  for(const e of run.events)if(!e.done)operations.set(e.label,1+(operations.get(e.label)||0))
  const max=Math.max(...operations.values())
  return <div className="lib-cost">
    <div className="row"><b>Thời gian {run.time}</b><b>Bộ nhớ {run.space}</b></div>
    <Growth cost={run.time}/>
    <p>Số lần thực hiện từng thao tác được đánh dấu trên dữ liệu hiện tại</p>
    {[...operations].map(([name,n])=><div className="lib-count" key={name}><span>{name}</span><Progress aria-label={name} max={max} value={n}/><b>{n}</b></div>)}
  </div>
}

function Workbench({run,id,playing,lang,setLang}:{run:Run;id:number;playing:boolean;lang:'cpp'|'py';setLang:(l:'cpp'|'py')=>void}){
  const [copied,copyStatus]=useState('')
  const [source,showSource]=useState(false)
  const [ratio,resize]=useState(54)
  const split=useRef<HTMLDivElement>(null)
  const events=useMemo(()=>run.events.map(e=>({line:e.py,first:!e.done,label:e.label})),[run])
  const mapping=useMemo(()=>new Map(run.marks.map(m=>[m.py,m[lang]])),[run,lang])
  const player=usePlayback(events,playing,mapping)
  const {at,seek,toggle}=player
  const current=run.events[at]
  useEffect(()=>{
    function keyboard(e:KeyboardEvent){
      if(!playing||e.altKey||e.ctrlKey||e.metaKey||e.target instanceof HTMLElement&&
        (e.target.isContentEditable||e.target.closest('input,button,select,textarea,summary,a,[role=separator],[role=slider],[role=dialog],[role=menu]')))return
      if(e.code==='Space')toggle()
      else if(e.key==='ArrowRight')seek(at+1)
      else if(e.key==='ArrowLeft')seek(at-1)
      else return
      e.preventDefault()
    }
    window.addEventListener('keydown',keyboard)
    return ()=>window.removeEventListener('keydown',keyboard)
  },[at,seek,toggle,playing])
  useEffect(()=>{
    if(!copied)return
    const timer=setTimeout(()=>copyStatus(''),2400)
    return ()=>clearTimeout(timer)
  },[copied])
  async function copy(){
    try{await navigator.clipboard.writeText(run[lang]);copyStatus('Đã chép')}
    catch{copyStatus('Không thể sao chép. Hãy chọn mã và sao chép thủ công.')}
  }
  function setWidth(n:number){resize(Math.round(Math.max(35,Math.min(65,n))))}
  return <>
    <Tabs className="view-tabs" value={source?'code':'demo'} onValueChange={value=>showSource(value==='code')}>
      <TabsList variant="line" className="lib-mobile" aria-label="Nội dung mô phỏng">
        <TabsTrigger value="demo">Mô phỏng</TabsTrigger>
        <TabsTrigger value="code">Mã nguồn</TabsTrigger>
      </TabsList>
      <TabsContent value={source?'code':'demo'} asChild>
        <div className="lib-split" ref={split} data-code={source} style={{'--split':ratio+'%'} as CSSProperties}>
          <section className="lib-stage">
            <h3 className="lib-stage-title">Mô phỏng</h3>
            <Diagram id={id} input={run.input} frame={current} prev={run.events[at-1]}/>
            <div className="vz-event" aria-live="polite">{current.label}</div>
            <h3>{current.done?'Biến':'Biến trước lệnh'}</h3>
            <div className="lib-vars">{Object.entries(current.vars).map(([name,value])=>
              <code key={name} data-changed={at>0&&JSON.stringify(value)!==JSON.stringify(run.events[at-1].vars[name])}>
                <b>{name}</b> = {JSON.stringify(value)}</code>)}</div>
            {(current.output||current.done)&&<div className="lib-output">Kết quả<pre>{current.output||'∅'}</pre></div>}
          </section>
          <div role="separator" className="lib-grip" tabIndex={0} aria-orientation="vertical" aria-label="Độ rộng vùng mô phỏng"
            aria-valuenow={ratio} aria-valuemin={35} aria-valuemax={65}
            onPointerDown={e=>e.currentTarget.setPointerCapture(e.pointerId)}
            onPointerMove={e=>{if(!e.currentTarget.hasPointerCapture(e.pointerId))return
              const box=split.current!.getBoundingClientRect();setWidth((e.clientX-box.left)*100/box.width)}}
            onDoubleClick={()=>resize(54)} onKeyDown={e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){
              e.preventDefault();setWidth(ratio+(e.key==='ArrowLeft'?-2:2))}}}/>
          <section className="lib-code">
            <div className="row between"><div className="vz-switch">{(['cpp','py'] as const).map(l=>
              <UiButton variant="option" size="fit" key={l} aria-pressed={lang===l} onClick={()=>{setLang(l);player.setNotice('');copyStatus('')}}>{l==='cpp'?'C++17':'Python'}</UiButton>)}</div>
              <UiButton variant="link" size="default" className="link" onClick={copy}>{copied==='Đã chép'?<Check size={16}/>:<Copy size={16}/>} {copied||'Sao chép'}</UiButton></div>
            <Source player={player} code={run[lang]} lines={[...mapping.values()]}/>
          </section>
        </div>
      </TabsContent>
    </Tabs>
    <Controls player={player}/>
    <details className="lib-key"><summary>Phím tắt</summary>Space để phát hoặc dừng · ← → để lùi hoặc tiến</details>
  </>
}

function Lesson({entry}:{entry:Entry}){
  const [lang,setLang]=useState<'cpp'|'py'>('cpp')
  const [run,update]=useState<Run>()
  const [input,edit]=useState('')
  const [busy,setBusy]=useState(false)
  const [error,warn]=useState('')
  const [version,bump]=useState(0)
  const [section,choose]=useState('')
  const controller=useRef<AbortController|null>(null)
  async function load(mode:'sample'|'custom'|'random'){
    const text=input.trim()
    const tokens=entry.id>=29&&entry.id<=37&&/^[a-z]+(?:\|[a-z]+)?$/i.test(text)
      ? Array.from(text.toLowerCase(),c=>String(c==='|'?-1:c.charCodeAt(0)-97)) : text.split(/[\s,]+/)
    if(mode==='custom'&&(tokens.length>24||tokens.some(x=>!/^[-+]?\d+$/.test(x)||Math.abs(Number(x))>999))){
      warn('Nhập từ 1 đến 24 số nguyên trong khoảng −999 đến 999.');return
    }
    controller.current?.abort()
    const req=new AbortController()
    controller.current=req
    warn('');setBusy(true)
    try{
      const next=await api<Run>('visualization/algorithms/'+entry.slug,
        mode==='sample'?{}:mode==='random'?{random:true,input:run?.input}:{input:tokens.map(Number)},req.signal)
      if(!req.signal.aborted){update(next);edit(next.input.join(' '));bump(n=>n+1)}
    }catch(e){if(!req.signal.aborted)warn((e as Error).message)}
    finally{if(!req.signal.aborted)setBusy(false)}
  }
  useEffect(()=>{void load('sample');return ()=>controller.current?.abort()},[entry.slug])
  const dirty=!!run&&input!==run.input.join(' ')
  return <div className="lib-main">
    <div className="lib-head"><div><small>{entry.group}</small><h2>{entry.title} <span>{entry.en}</span></h2></div>
      <div className="row">{['Giới thiệu','Độ phức tạp','Luyện tập'].map(name=>
        <UiButton variant="ghost" size="fit" key={name} aria-expanded={section===name} onClick={()=>choose(name===section?'':name)}>{name}</UiButton>)}</div>
    </div>
    {run&&section&&<div className="lib-details">{section==='Giới thiệu'?<>
      <p>{run.intro}</p><p><b>Đầu vào </b>{run.rule}</p><p><b>Ví dụ hiện tại </b>{run.input.join(' ')} → {run.result||'∅'}</p>
    </>:section==='Độ phức tạp'?<Cost run={run}/>:<Practice codes={run.practice}/>}</div>}
    {run&&<form className="lib-form" onSubmit={e=>{e.preventDefault();void load('custom')}}>
      <label htmlFor="lib-input">{run.rule} {entry.id>=29&&entry.id<=37&&([34,35,37].includes(entry.id)?'Có thể nhập trực tiếp ababa|aba.':'Có thể nhập trực tiếp chữ a–z.')}</label>
      <div className="row">
        <UiInput id="lib-input" className="grow" aria-label="Dữ liệu mô phỏng" value={input} maxLength={150} disabled={busy} onChange={e=>{edit(e.target.value);warn('')}}/>
        <UiButton variant="default" size="default" disabled={busy} className="btn primary">Áp dụng</UiButton>
        <UiButton variant="outline" size="default" type="button" disabled={busy} className="btn" onClick={()=>load('random')} title="Dữ liệu ngẫu nhiên" aria-label="Dữ liệu ngẫu nhiên"><Shuffle size={16}/></UiButton>
        <UiButton variant="outline" size="default" type="button" disabled={busy} className="btn" onClick={()=>load('sample')} title="Dữ liệu mẫu" aria-label="Dữ liệu mẫu"><RotateCcw size={16}/></UiButton>
      </div>
    </form>}
    {error&&<div role="alert" className="error">{error} {!run&&<UiButton variant="link" size="fit" onClick={()=>load('sample')}>Thử lại</UiButton>}</div>}
    {busy&&<div role="status" className="notice">Đang tạo mô phỏng…</div>}
    {dirty&&<div className="notice">Chưa áp dụng thay đổi. Mô phỏng bên dưới vẫn dùng dữ liệu trước.</div>}
    {run&&<Workbench lang={lang} setLang={setLang} key={version} run={run} id={entry.id} playing={!busy&&!dirty}/>}
  </div>
}

export default function Library({slug}:{slug:string}){
  const {data,error,reload}=useApi<{items:Entry[]}>('visualization/algorithms')
  if(error||!data)return <Pending error={error} retry={reload} label="Đang tải danh mục…"/>
  const entry=data.items.find(e=>e.slug===slug)
  if(!entry)return <a className="link" href="#/visualize">Không tìm thấy thuật toán. Về danh mục</a>
  return <div className="library"><Directory items={data.items} entry={entry}/><Lesson key={slug} entry={entry}/></div>
}
