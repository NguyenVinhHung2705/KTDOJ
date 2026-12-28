import {Button as UiButton} from '@/components/ui/button'
import { useId, useLayoutEffect, useRef, useState } from 'react'
import { ChevronLeft, ChevronRight } from 'lucide-react'
import type { Snapshot, Trace, TraceEvent, Operation } from './Visualize'
import type { Value } from './ArrayMemory'
import { display, isRef, type Player, type Structure, type Scalar } from './traceModel'

export function Euclid({op, pause,advance}:{op:Operation; pause:()=>void;advance:Player['advanceDiagram']}) {
  const [step,set]=useState(0)
  let a=Math.abs(op.a), b=Math.abs(op.b!)
  if(a<b) [a,b]=[b,a]
  const rows = []
  // This is a mathematical illustration. The intrinsic itself is one trace event.
  while(b) {
    const r=Number(BigInt(a)%BigInt(b))
    rows.push({a,b,r})
    a=b
    b=r
  }
  const row=rows[step]
  useLayoutEffect(()=>{
    advance.current=step<rows.length-1?()=>set(step+1):null
    return ()=>{advance.current=null}
  },[step,rows.length,advance])
  const move=(i:number)=>{pause();set(i)}
  return <div className="tv-euclid">
    <div className="tv-flex"><strong>Ước chung lớn nhất</strong><span>Minh họa Euclid · |a| và |b|</span></div>
    {row && <>
      {[row.a,row.b].map((v,i)=><div className="tv-length" key={i}>
        <b>{v}</b><div><i style={{width:100*v/row.a+'%'}}/></div>
      </div>)}
      <div className="tv-equation">
        <UiButton variant="outline" size="default" className="btn" disabled={!step} aria-label="Phép chia trước" onClick={()=>move(step-1)}><ChevronLeft/></UiButton>
        <strong>{row.a} % {row.b} = <em>{row.r}</em></strong>
        <UiButton variant="outline" size="default" className="btn" disabled={step===rows.length-1} aria-label="Phép chia sau" onClick={()=>move(step+1)}><ChevronRight/></UiButton>
      </div>
      <div className="tv-center">{step+1}/{rows.length} · {row.r?`Xét tiếp cặp (${row.b}, ${row.r})`:'Số dư bằng 0. Dừng tại '+row.b+'.'}</div>
    </>}
      {!row&&<div className="tv-center">{a===0?'Cả hai số bằng 0.': 'Một số bằng 0. Ước chung lớn nhất bằng trị tuyệt đối của số còn lại.'}</div>}
  </div>
}

export function Bits({op,number}:{op?:Operation;number?:number}){
  const count=op?.op.startsWith('__builtin')
  const values=op?[op.a,...(op.b===null?[]:[op.b]),Number(op.value)]:[number!]
  const width=count ? (op?.op.endsWith('ll')?64:32) : Math.min(64, Math.max(8,...values.map(x=>Math.ceil((Math.abs(x).toString(2).length+Number(x<0))/8)*8)))
  return <div className="tv-scroll"><div className="tv-bits">
    {values.map((v,i)=><div key={i}><b>{!i?'':i===values.length-1?'=':op?.op} {v}</b>
      {BigInt.asUintN(width,BigInt(v)).toString(2).padStart(width,'0').split('').map((bit,j)=>
        <span key={j} title={'Bit '+(width-j-1)} data-on={bit==='1'}>{bit}</span>)}
    </div>)}
  </div></div>
}

function useFollow(target:string) {
  const area=useRef<HTMLDivElement>(null)
  useLayoutEffect(()=>{
    const box=area.current
    const item=box?.querySelector<HTMLElement>('[data-focus="true"]')
    if(!box||!item)return
    const b=box.getBoundingClientRect(),r=item.getBoundingClientRect()
    if(r.left<b.left||r.right>b.right) box.scrollLeft+=r.left-b.left-(b.width-r.width)/2
    if(r.top<b.top||r.bottom>b.bottom) box.scrollTop+=r.top-b.top-(b.height-r.height)/2
  },[target])
  return area
}

type ArrayProps = {
  items: Value[]; old?: Value[]; marks?: Record<string,string>; pointers?: Record<string,string>
  shape?: 'stack'|'queue'|'array'; range?: [number,number]; swap?:boolean; animate?:boolean
}
export function Cells({items, old=[],marks={},pointers={},shape='array',range,swap,animate=true}:ArrayProps) {
  const values=items.filter((v):v is number=>typeof v==='number')
  const max=Math.max(1,...values.map(Math.abs))
  const chart=shape==='array' && values.length>0
  const changed=items.map((v,i)=>old[i]!==v?i:-1).filter(i=>i>=0)
  const focus=Object.keys(marks).find(i=>marks[i]==='write')??Object.keys(marks)[0]??Object.keys(pointers)[0]
  const area=useFollow(String(focus))
  const exchanges=swap && changed.length===2 && changed.every((i,j)=>items[i]===old[changed[1-j]])
  useLayoutEffect(()=>{
    const el=area.current
    if (!el||!animate||window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const cells=Array.from(el.querySelectorAll<HTMLElement>('.tv-cell'))
    for(const cell of cells) cell.getAnimations().forEach(x=>x.cancel())
    if(exchanges){
      changed.forEach((index,j)=>{
        const to=cells[index], from=cells[changed[1-j]]
        const dx=from.offsetLeft-to.offsetLeft, dy=from.offsetTop-to.offsetTop
        to.animate([{transform:`translate(${dx}px,${dy}px)`},{transform:`translate(${dx/2}px,${dy/2+(j?20:-20)}px)`},{transform:'translate(0,0)'}],{duration:390,easing:'ease-out'})
      })
    } else if (old.length>0 && (shape==='queue'||shape==='stack') && old.length!==items.length) {
      const push=items.length>old.length
      const frames=shape==='stack'?'translateY(-32px)':'translateX(42px)'
      for(const cell of push?cells.slice(-1):cells) cell.animate([{transform:frames,opacity:.25},{transform:'none',opacity:1}],{duration:260})
    }
  },[items,animate,exchanges,shape,old])
  return <div ref={area} className={'tv-scroll tv-'+shape}>
    <div className="tv-cells">
      {!items.length&&<span>Rỗng</span>}
      {items.map((v,i)=>{
        const tag=shape==='stack'&&i===items.length-1?'Đỉnh':shape==='queue'?(i===0?'Đầu':i===items.length-1?'Cuối':''):pointers[i]
        return <div key={i} className="tv-cell" data-focus={String(i)===focus}
          data-muted={range && (i<range[0]||i>range[1])} data-mode={marks[i]??(tag?'cursor':undefined)}>
          <small>{tag||' '}</small>
          {chart && <div className="tv-column"><i data-negative={Number(v)<0} style={{height:typeof v==='number'?Math.max(2,Math.abs(v)*100/max)+'%':0}}/></div>}
          <b title={display(v)}>{display(v)}</b><span>{i}</span>
        </div>
      })}
    </div>
  </div>
}

type Board = { array:Structure; state:Snapshot; event:TraceEvent }
export function CharacterGrid({array,state,event,data}:Board & {data:Trace}){
  const area=useFollow(String(event.after))
  if(!array.rows.length)return <p>Chọn một mảng hai chiều để xem lưới.</p>
  // Keep the final distance overlay while the caller prints the BFS result.
  // Only follow returns with the same grid, never borrow a future state.
  let snapshot=state
  for(let at=event.after;at>0;at--){
    const e=data.events[at-1]
    if(!['return','print'].includes(e.kind))break
    if(!data.states[at-1].heap[array.id])break
    snapshot=data.states[at-1]
  }
  const vars=snapshot.frames.at(-1)!.vars
  const dist=vars.dist??vars.distance
  const rows=isRef(dist)&&dist.ref!==Number(array.id)?snapshot.heap[dist.ref]:undefined
  const distances=rows?.length===array.rows.length&&rows.every((row,i)=>isRef(row)&&
    snapshot.heap[row.ref]?.length===state.heap[array.rows[i]].length)?rows:undefined
  const width=Math.max(...array.rows.map(id=>state.heap[id].length))
  const position=event.coordinate
  return <>
    <div className="tv-scroll tv-tiles" ref={area} aria-label={'Lưới '+array.name}>
      {array.rows.map((id,i)=>{
        const row=distances?.[i]
        const d=isRef(row)?snapshot.heap[row.ref]:undefined
        return <div key={id}>
          {state.heap[id].map((v,j)=>{
            const value=d?.[j]
            const number=typeof value==='number'&&value>=0?value:undefined
            const access=event.accesses?.[id]?.[j]??(isRef(row)?event.accesses?.[row.ref]?.[j]:undefined)
            const focus=position?position.row===i&&position.column===j:access==='write'
            const current=vars.i===i&&vars.j===j
            const symbol=v==='\0'?'':display(v)
            const hint='('+i+', '+j+') '+symbol+(number===undefined?'':' · Khoảng cách '+number)
            return <span key={j} title={hint} aria-label={hint} data-focus={focus} data-current={current}
              data-kind={symbol==='*'?'wall':symbol==='C'?'goal':number!==undefined?'visited':'free'}
              data-read={access==='read'} data-small={width>8}>
              {symbol==='.'&&number!==undefined?number:symbol}
              {symbol!=='.'&&number!==undefined&&<small>{number}</small>}
            </span>
          })}
        </div>
      })}
    </div>
    <div className="tv-center">* vật cản · C đích{distances&&' · Số trong ô là khoảng cách'}
      {typeof vars.i==='number'&&typeof vars.j==='number'&&' · Đang xét ('+vars.i+', '+vars.j+')'}</div>
  </>
}

export function Grid({array,state,event}:Board){
  const marker=useId()
  const rows=array.rows.length?array.rows:[array.id]
  const width=82,height=54,cols=Math.max(1,...rows.map(id=>state.heap[id].length))
  const reads:{x:number;y:number}[]=[],writes:{x:number;y:number}[]=[]
  const cells=rows.flatMap((id,r)=>state.heap[id].map((v,c)=>{
    const pos={x:(c+1)*width,y:(r+1)*height}
    const mode=event.accesses?.[id]?.[c]
    if(event.reads?.[id]?.[c]) reads.push(pos)
    if(mode==='write') writes.push(pos)
    return <g key={r+':'+c} transform={`translate(${pos.x} ${pos.y})`} data-mode={mode} data-focus={mode==='write'}>
      <title>{array.name}[{array.rows.length?r+'][':''}{c}] = {display(v)}</title>
      <rect x="-33" y="-19" rx="7" width="66" height="38"/>
      <text dy="5" textLength={display(v).length>8?58:undefined} lengthAdjust="spacingAndGlyphs">{display(v)}</text>
    </g>
  }))
  const ref=useFollow(String(event.after))
  return <div className="tv-scroll" ref={ref}>
    <svg className="tv-grid" width={(cols+1)*width} height={(rows.length+1)*height}>
      <defs><marker id={marker} markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto"><path d="M0,0 L5,2.5 L0,5Z" fill="var(--tv-blue)"/></marker></defs>
      {Array.from({length:cols},(_,i)=><text key={i} x={(i+1)*width} y={23}>{i}</text>)}
      {rows.map((_,r)=><text key={r} x={25} y={(r+1)*height+5}>{array.rows.length?r:''}</text>)}
      {cells}
      {writes.length===1 && reads.map(({x,y},i)=>{
        const end=writes[0],dx=end.x-x,dy=end.y-y
        if(!dx&&!dy)return null
        const t=Math.max(Math.abs(dx)/34,Math.abs(dy)/20)
        return <line key={i} x1={x+dx/t} y1={y+dy/t} x2={end.x-dx/t} y2={end.y-dy/t}
          stroke="var(--tv-blue)" strokeWidth="2.5" markerEnd={'url(#'+marker+')'}/>
      })}
    </svg>
  </div>
}

type Point={x:number;y:number}
function layout(n:number,edges:number[][],tree:boolean){
  const size=Math.max(264,n*21)
  const ring=()=>Array.from({length:n},(_,i)=>{
    const angle=2*Math.PI*i/n-Math.PI/2
    return {x:size/2+(size/2-32)*Math.cos(angle),y:size/2+(size/2-32)*Math.sin(angle)}
  })
  if(!tree)return ring()
  const child=new Set(edges.map(([,b])=>b))
  const roots=Array.from({length:n},(_,i)=>i).filter(i=>!child.has(i))
  if(roots.length!==1||edges.length!==n-1||child.size!==n-1)return null
  const points:Point[]=[]
  let left=0
  function place(id:number,level:number):number{
    const children=edges.filter(([a])=>a===id).map(([,b])=>place(b,level+1))
    const x=children.length?(children[0]+children[children.length-1])/2:42+(left++)*88
    points[id]={x,y:32+level*80}
    return x
  }
  place(roots[0],0)
  return points.filter(Boolean).length===n?points:null
}

export function Network({array,state,tree,matrix,visited,cursor,event}:Board & {
  tree:boolean;matrix:boolean;visited?:Structure;cursor?:Scalar
}){
  const marker=useId()
  const n=array.items.length
  const edges:number[][]=[]
  const bad=<p role="status">Dữ liệu chưa khớp. Chọn danh sách kề, ma trận kề vuông hoặc cây có gốc với chỉ số từ 0. Mảng cha dùng −1 cho gốc.</p>
  if(!n)return <p>Chưa có đỉnh.</p>
  if(!array.rows.length){
    if(!tree)return bad
    for(const [i,v] of array.items.entries()){
      if(v===-1) continue
      if(typeof v!=='number'||v<0||v>=n)return bad
      edges.push([v,i])
    }
  }else{
    for(const [i,id] of array.rows.entries()){
      const row=state.heap[id]
      if(matrix&&row.length!==n)return bad
      for(const [j,v] of row.entries()){
        if(typeof v!=='number'||(!matrix&&(v<0||v>=n)))return bad
        if(!matrix||v!==0) edges.push([i,matrix?j:v])
      }
    }
  }
  const points=layout(n,edges,tree)
  if(!points)return bad
  const w=Math.max(...points.map(p=>p.x))+42,h=Math.max(...points.map(p=>p.y))+40
  return <div className="tv-scroll">
    <svg className="tv-net" viewBox={`0 0 ${w} ${h}`} style={{width:Math.max(300,w),height:h}}>
      <defs><marker id={marker} markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6Z" fill="context-stroke"/></marker></defs>
      {edges.map(([a,b],i)=>{
        const p=points[a], q=points[b],dx=q.x-p.x,dy=q.y-p.y
        const t=23/(Math.hypot(dx,dy)||1)
        const d=a===b?`M${p.x-15} ${p.y-12} c-24 -29 54 -29 30 0`:
          `M${p.x+dx*t} ${p.y+dy*t} L${q.x-dx*t} ${q.y-dy*t}`
        return <path key={i} d={d} fill="none" strokeWidth="2" markerEnd={'url(#'+marker+')'}
          stroke={a===cursor?.value?'var(--tv-blue)':'var(--vz-fg)'}/>
      })}
      {points.map(({x,y},i)=><g key={i} transform={`translate(${x} ${y})`}
        data-mode={cursor?.value===i?'write':visited?.items[i]?'read':undefined}>
        <circle r="19"/><text dy="5">{i}</text>
      </g>)}
    </svg>
    <div className="tv-center">{cursor&&`${cursor.name} = ${display(cursor.value)} · Đỉnh hiện tại`}
      {visited&&` · ${visited.name} ≠ 0 đánh dấu đỉnh đã thăm`}</div>
    {visited && event.accesses?.[visited.id] && <div className="tv-center">Truy cập {visited.name} tại {Object.keys(event.accesses[visited.id]).join(', ')}</div>}
  </div>
}

export function Calls({data,at}:{data:Trace;at:number}){
  const current=data.states[at+1]
  const nodes=new Map<number,{name:string;args:string;children:number[];result?:string}>()
  const roots:number[]=[]
  for(let i=0;i<=at;i++){
    const e=data.events[i],s=data.states[i+1]
    if(e.kind==='call'){
      const f=s.frames[s.frames.length-1]
      const parent=nodes.get(s.frames[s.frames.length-2]?.id)
      nodes.set(f.id,{name:f.name,args:Object.values(f.vars).map(display).join(', '),children:[]})
      ;(parent?.children??roots).push(f.id)
    }else if(e.kind==='return'){
      const node=nodes.get(e.frame)
      if(node) node.result=display(s.result)
    }
  }
  function render(id:number):React.ReactNode{
    const n=nodes.get(id)!
    return <li key={id}><code data-focus={current.frames.at(-1)?.id===id} data-done={n.result!==undefined}>
      {n.name}({n.args}){n.result!==undefined?' → '+n.result:''}</code>
      {!!n.children.length&&<ul>{n.children.map(render)}</ul>}</li>
  }
  const ref=useFollow(String(at))
  return <div className="tv-scroll tv-calls" ref={ref}>{roots.length?<ul>{roots.map(render)}</ul>:<span>Chưa gọi hàm con.</span>}</div>
}
