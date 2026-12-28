import {Button as UiButton} from '@/components/ui/button'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import { useMemo, useState } from 'react'
import { Activity, SlidersHorizontal, X } from 'lucide-react'
import { Bits, Calls, Cells, CharacterGrid, Euclid, Grid, Network } from './TraceDiagrams'
import { bitOp, describeOperation, display, explain, gcdOp, inspect, modes, statsFor,
  type Binding, type Player, type Scalar, type Structure, type View } from './traceModel'
import type { Trace } from './Visualize'

function History({data,at,variable,jump}:{data:Trace;at:number;variable:Scalar;jump:(i:number)=>void}){
  const points=data.states.slice(1,at+2).flatMap((s,i)=>{
    const value=s.frames.find(f=>f.id===variable.frame)?.vars[variable.name]
    return typeof value==='number'?[{i,value}]:[]
  })
  if(!points.length)return null
  const values=points.map(p=>p.value)
  const lo=Math.min(...values),hi=Math.max(...values)
  const changes=points.filter((p,i)=>p.value!==points[i-1]?.value)
  return <div className="tv-history">
    <div className="tv-flex"><b>Lịch sử {variable.name}</b><span>{lo} → {hi} · {changes.length} mốc</span></div>
    <svg viewBox="0 0 500 60" preserveAspectRatio="none" role="img" aria-label={'Giá trị của '+variable.name+' theo bước'}>
      <polyline stroke="var(--tv-blue)" strokeWidth="2.5" vectorEffect="non-scaling-stroke" fill="none"
        points={points.map((p,i)=>[5+490*i/Math.max(1,points.length-1),hi===lo?30:54-48*(p.value-lo)/(hi-lo)].join(',')).join(' ')}/>
    </svg>
    <div className="tv-trail">{changes.map(p=><UiButton variant="embedded" size="embedded" key={p.i} onClick={()=>jump(p.i)}>Bước {p.i+1} · {p.value}</UiButton>)}</div>
  </div>
}

type Props={data:Trace; player:Player; binding:Binding; bind:(b:Binding)=>void; teaching:boolean}
export default function TraceScene({data,player:p,binding,bind,teaching}:Props){
  const [watch,setWatch]=useState('')
  const [settings,open]=useState(false)
  const [expanded,expand]=useState(true)
  const e=data.events[p.at], state=data.states[e.after], before=data.states[e.before]
  const {arrays,scalars}=useMemo(()=>inspect(state,before),[state,before])
  const {structures,totals}=useMemo(()=>statsFor(data),[data])
  const stats=totals[p.at]
  const operations=e.operations??[]
  const bit=[...operations].reverse().find(o=>bitOp(o.op))
  const gcd=operations.find(o=>gcdOp(o.op))
  const current=state.frames.at(-1)!
  const scope=scalars.filter(s=>s.frame===current.id||s.frame===0)
  const scalar=(names:string[])=>scope.find(s=>names.includes(s.name)&&typeof s.value==='number')
  const auto=(a:Structure):View=>{
    if(structures[a.id]==='characters')return 'tiles'
    if(structures[a.id]==='stack'||structures[a.id]==='queue')return structures[a.id] as View
    if(a.rows.length){
      if(a.name==='tree')return 'tree'
      if(['adj','graph'].includes(a.name))return structures[a.id]==='matrix'?'matrix':'graph'
      return 'dp'
    }
    if(/^dp$/i.test(a.name))return 'dp'
    if(a.name==='queue')return 'queue'
    if(a.name==='stack')return 'stack'
    return 'array'
  }
  const cursor=binding.cursor?scalars.find(s=>s.key===binding.cursor):scalar(['u','node','cur','current'])
  const visited=binding.mark?arrays.find(a=>a.id===binding.mark):arrays.find(a=>['visited','seen','vis'].includes(a.name))
  const primary=binding.ref?arrays.find(a=>a.id===binding.ref):
    arrays.find(a=>auto(a)==='tiles')??arrays.find(a=>['tree','graph','matrix','dp'].includes(auto(a)))??arrays.find(a=>['stack','queue'].includes(auto(a)))
      ??arrays.find(a=>e.accesses?.[a.id])??arrays[0]
  const mode=binding.view==='auto'?(primary?auto(primary):'auto'):binding.view
  const net=['graph','tree','matrix'].includes(mode)
  const bits=binding.view==='bits'
  const callTree=mode==='calls'||(binding.view==='auto'&&stats.calls>0&&!net&&mode!=='tiles'&&!gcd&&!bit)
  const selected=scalars.find(s=>s.key===watch)
  const showArray=(a:Structure,view:View)=>{
    const pointers:Record<string,string>={}
    const candidates=binding.cursor?(cursor?[cursor]:[]):scope.filter(v=>['i','j','k','l','r','lo','hi','left','right','mid','best','pos','pivot','end'].includes(v.name))
    for(const v of candidates) if(typeof v.value==='number'&&v.value>=0&&v.value<a.items.length)
      pointers[v.value]=[pointers[v.value],v.name].filter(Boolean).join(',')
    const l=scalar(['left','lo','l'])?.value,r=scalar(['right','hi','r'])?.value
    const range=typeof l==='number'&&typeof r==='number'&&scalar(['mid'])?[l,r] as [number,number]:undefined
    const board={array:a,state,event:e}
    const collection=view==='queue'||view==='stack'
    return <section key={a.id} className="tv-structure">
      <div className="tv-flex"><strong>{a.name} <small>· {a.items.length} {a.rows.length?'hàng':'phần tử'}</small></strong>
        <span>{modes[view]}</span></div>
      {view==='tiles'?<CharacterGrid {...board} data={data}/>:view==='dp'?<Grid {...board}/>:view==='graph'||view==='matrix'||view==='tree'?
        <Network {...board} tree={view==='tree'} matrix={view==='matrix'} visited={visited} cursor={cursor}/>:
        <Cells items={a.items} old={before.heap[a.id]} pointers={pointers} marks={e.accesses?.[a.id]}
          shape={collection?view:'array'} range={range} swap={!!e.swaps}/>}
    </section>
  }
  const pause=()=>p.seek(p.at)
  const set=(change:Partial<Binding>)=>{pause();bind({...binding,...change})}
  const activeBits=binding.cursor?cursor:scope.find(s=>typeof s.value==='number')
  const side=arrays.filter(a=>a!==primary && ((mode!=='tiles'&&a!==visited&&e.accesses?.[a.id])||['queue','stack'].includes(auto(a))))
  const visibleOps=operations.filter(o=>o!==gcd||binding.view!=='auto'||!expanded)
  const numeric=scope.filter(s=>typeof s.value==='number')
  return <section className="tv-scene">
    <div className="tv-flex tv-title">
      <h3>{teaching?'Trình chiếu':'Mô phỏng'} <small>· Dòng {e.line}</small></h3>
      <UiButton variant="embedded" size="embedded" className="tv-link" aria-expanded={settings} onClick={()=>{pause();open(!settings)}}>
        {settings?<X/>:<SlidersHorizontal/>}{settings?'Đóng':modes[binding.view]}</UiButton>
    </div>
    {settings&&<div className="tv-fields">
      <label>Kiểu hiển thị<UiNativeSelect inline value={binding.view} onChange={ev=>set({view:ev.target.value as View})}>
        {Object.entries(modes).map(([key,name])=><option key={key} value={key}>{name}</option>)}
      </UiNativeSelect></label>
      {!bits&&mode!=='calls'&&<label>Dữ liệu<UiNativeSelect inline value={binding.ref} onChange={ev=>set({ref:ev.target.value})}>
        <option value="">Tự động</option>
        {arrays.map(a=><option key={a.id} value={a.id}>{a.name} · #{a.id}</option>)}
      </UiNativeSelect></label>}
      {mode!=='calls'&&mode!=='tiles'&&<label>{bits?'Giá trị':net?'Đỉnh hiện tại':'Chỉ số'}<UiNativeSelect inline value={binding.cursor} onChange={ev=>set({cursor:ev.target.value})}>
        <option value="">Tự động</option>
        {numeric.map(s=><option key={s.key} value={s.key}>{s.name} · #{s.frame}</option>)}
      </UiNativeSelect></label>}
      {net&&<label>Đã thăm<UiNativeSelect inline value={binding.mark} onChange={ev=>set({mark:ev.target.value})}>
        <option value="">Tự động</option>
        {arrays.map(a=><option key={a.id} value={a.id}>{a.name} · #{a.id}</option>)}
      </UiNativeSelect></label>}
      <UiButton variant="embedded" size="embedded" className="tv-link" onClick={()=>set({view:'auto',ref:'',cursor:'',mark:''})}>Đặt lại</UiButton>
    </div>}
    <div className="tv-visual" data-network={net||mode==='tiles'} data-grid={mode==='tiles'}>
      {scope.length>0&&<div className="tv-vars">
        {scope.map(s=><UiButton variant="embedded" size="embedded" key={s.key} aria-pressed={s.key===watch} title={'Theo dõi '+s.name+' · khung '+s.frame}
          disabled={typeof s.value!=='number'} data-changed={s.prior!==s.value}
          onClick={()=>{pause();setWatch(watch===s.key?'':s.key)}}>
          <span>{s.name}</span>
          <strong key={display(s.value)}>{s.prior!=null&&s.prior!==s.value&&<small>{display(s.prior)} → </small>}{display(s.value)}</strong>
        </UiButton>)}
      </div>}
      {selected&&<History data={data} at={p.at} variable={selected} jump={p.seek}/>}
      {gcd&&binding.view==='auto'&&<>
        <UiButton variant="embedded" size="embedded" className="tv-link tv-center" aria-expanded={expanded} onClick={()=>{pause();expand(!expanded)}}>{expanded?'Thu gọn Euclid':'Xem từng phép chia'}</UiButton>
        {expanded&&<Euclid key={p.at} op={gcd} pause={pause} advance={p.advanceDiagram}/>}
      </>}
      {bits?typeof activeBits?.value==='number'?<Bits number={activeBits.value}/>:<p>Chọn một biến số nguyên đã khởi tạo.</p>:
        binding.view==='auto'&&bit&&<Bits op={bit}/>}
      {callTree&&<Calls data={data} at={p.at}/>}
      {!bits&&mode!=='calls'&&primary&&showArray(primary,mode)}
      {!bits&&mode!=='calls'&&!primary&&binding.view!=='auto'&&<p>Chưa có mảng ở bước này. Tiến đến dòng khai báo rồi chọn dữ liệu.</p>}
      {binding.view==='auto'&&side.map(a=>showArray(a,auto(a)))}
      {e.kind==='branch'&&<div className="tv-branch"><b>Điều kiện</b>
        <span data-yes={e.condition}>↙ Đúng</span><span data-yes={!e.condition}>↘ Sai</span></div>}
      {visibleOps.length>0&&<div className="tv-ops">{visibleOps.map((o,i)=><code key={i}>{describeOperation(o)}</code>)}
        {e.truncated&&<span>16 phép tính đầu</span>}</div>}
      {!scope.length&&!arrays.length&&!operations.length&&!callTree&&<div className="tv-start"><Activity/>{e.label}</div>}
      {arrays.length>0&&!bits&&mode!=='calls'&&mode!=='tiles'&&<small className="tv-legend"><i/>Đọc <i/>Ghi / hiện tại <i/>Chỉ số</small>}
    </div>
    <div className="tv-explain" aria-live="polite">{explain(e,scalars,arrays,before,state)}</div>
    <div className="tv-totals">
      <span><b>{stats.comparisons}</b> so sánh</span><span><b>{stats.swaps}</b> đổi chỗ</span>
      <span title={stats.calls+' hàm tự viết, '+stats.builtins+' lời gọi có sẵn'}><b>{stats.calls+stats.builtins}</b> lần gọi hàm</span>
      <span><b>{stats.loops}</b> lượt lặp</span>
    </div>
  </section>
}
