import {Table as UiTable} from '@/components/ui/table'
import { useEffect, useRef } from 'react'
import type {Frame} from './Library'

type Props={id:number;input:number[];frame:Frame;prev?:Frame}
type Edge=[number,number,number?]
type Point=[number,number]
const list=(v:unknown):number[]=>Array.isArray(v)?v:[]
const number=(v:unknown)=>typeof v==='number'?v:-1
const matrix=(v:unknown):number[][]=>Array.isArray(v)&&v.every(Array.isArray)?v:[]
const value=(x:unknown)=>typeof x==='boolean'?Number(x):x===null?'–':JSON.stringify(x)

function Network({id,input:a,frame:{vars:s}}:Props){
  const bip=id===90, bst=id===99, avl=id===56, heap=id===57, seg=id===54, sets=id===53
  const tree=(id>=96&&id<=100)||avl||heap||seg||sets||id===101||id===102
  const directed=[75,76,77,80,81,82,83,84,85,89,90].includes(id)
  const weighted=[75,76,77,80,82,83,84,89,91,92].includes(id)
  const keys=heap?list(s.heap):seg?list(s.tree).slice(1):a
  const n=bip?a[0]+a[1]:tree&&!sets&&id<=100?keys.length:a[0]
  const edges:Edge[]=[]
  const parent=list(s.parent), left=list(s.left), right=list(s.right), child=matrix(s.child)
  if(sets)parent.forEach((v,i)=>{if(i!==v)edges.push([v,i])})
  else if(avl||bst){
    for(let i=0;i<n;i++)for(const v of avl?child[i]||[]:[left[i],right[i]])if(v>=0)edges.push([i,v])
  }else if(tree&&id<=100){
    for(let i=1;i<n;i++)edges.push([Math.floor((i-1)/2),i])
  }else{
    for(let i=bip?2:id===101?3:1;i<a.length;i+=weighted?3:2)edges.push([a[i],a[i+1]+(bip?a[0]:0),weighted?a[i+2]:undefined])
  }
  const width=tree?Math.max(400,n*25):400
  const coords:Point[]=Array.from({length:n},(_,i)=>{
    const t=i*Math.PI*2/n-Math.PI/2
    return bip?[i<a[0]?90:310,24+202*((i<a[0]?i:i-a[0])+.5)/(i<a[0]?a[0]:a[1])]:
      [200+154*Math.cos(t),125+101*Math.sin(t)]
  })
  if(tree){
    const depth=new Map<number,number>()
    const queue=Array.from({length:n},(_,i)=>i).filter(i=>id>=101?i===0:!edges.some(e=>e[1]===i))
    for(const i of queue)depth.set(i,0)
    for(const i of queue)for(const [u,v] of edges){
      const next=u===i?v:id>=101&&v===i?u:-1
      if(next>=0&&!depth.has(next)){depth.set(next,depth.get(i)!+1);queue.push(next)}
    }
    const max=Math.max(1,...depth.values())
    for(const [i,d] of depth){
      const level=queue.filter(k=>depth.get(k)===d)
      coords[i]=[width*(level.indexOf(i)+.5)/level.length,24+200*d/max]
    }
  }
  const focus=tree?[s.i,s.u,s.v,s.p,s.q]:[s.u,s.v,s.x,s.y]
  const dist=list(s.dist), visited=list(s.visited??s.seen)
  const r=tree&&n>15?12:16
  return <div className="diagram-scroll"><svg className="lib-network" role="img" aria-label={tree?'Cây và các nút đang xét':'Các đỉnh và cạnh đang xét'} style={{minWidth:tree?width*.82:295}} viewBox={'0 0 '+width+' 254'}>
    <defs><marker id="lib-arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto-start-reverse"><path d="M0 0L6 3L0 6z" fill="#646e80"/></marker></defs>
    {edges.map(([u,v,w],i)=>{
      if(!coords[u]||!coords[v])return null
      const [x,y]=coords[u],[a,b]=coords[v], len=Math.hypot(a-x,b-y)||1
      const dx=(a-x)/len,dy=(b-y)/len
      const bend=edges.slice(0,i).filter(e=>e[0]===u&&e[1]===v).length*26+(directed&&edges.some(e=>e[0]===v&&e[1]===u)?18:0)
      const mx=(x+a)/2-dy*bend,my=(y+b)/2+dx*bend
      const hot=u===s.u&&v===s.v||(!directed&&u===s.v&&v===s.u)
      return <g key={i}>
        <path d={u===v?'M'+(x-12)+' '+y+'c-32 32 32 32 24 0':'M'+x+' '+y+'Q'+mx+' '+my+' '+(a-dx*(r+1))+' '+(b-dy*(r+1))}
          stroke={hot?'var(--brand)':'#97a2b0'} strokeWidth={hot?3:1.6} fill="none" markerEnd={directed?'url(#lib-arrow)':undefined}/>
        {w!==undefined&&<text x={mx+dy*bend/2} y={my-dx*bend/2+4} stroke="white" strokeWidth="5" paintOrder="stroke">{w}</text>}
      </g>
    })}
    {coords.map(([x,y],i)=>{
      const hot=focus.includes(seg?i+1:i), key=tree&&!sets&&id<=100?keys[i]:bip&&i>=a[0]?i-a[0]:i
      return <g key={i} transform={'translate('+x+' '+y+')'}>
        <circle r={r} fill={hot?'var(--brand)':visited[i]?'#def7ed':'white'} stroke={hot?'var(--brand)':'#65748b'} strokeWidth="1.5"/>
        <text y={4} fill={hot?'white':'#1b1e23'} fontSize={String(key).length>3?9:12}>{key}</text>
        {typeof dist[i]==='number'&&<text y={-17} stroke="white" strokeWidth="3" paintOrder="stroke">{dist[i]>=1000000?'∞':dist[i]}</text>}
      </g>
    })}
  </svg></div>
}

function Geometry({input,id,frame:{vars:s}}:Props){
  const points:Point[]=Array.from({length:input.length/2},(_,i)=>[input[i*2],input[i*2+1]])
  const xs=points.map(p=>p[0]),ys=points.map(p=>p[1])
  const minX=Math.min(...xs),minY=Math.min(...ys)
  const w=Math.max(...xs)-minX,h=Math.max(...ys)-minY,scale=Math.min(342/(w||1),184/(h||1))
  const pos=([x,y]:number[])=>[200+scale*(x-minX-w/2),117-scale*(y-minY-h/2)]
  const path=(pts:number[][],closed=false)=><polyline fill={closed?'#9e1a2312':'none'} stroke="var(--brand)" strokeWidth="2.2"
    points={(closed&&pts.length?[...pts,pts[0]]:pts).map(p=>pos(p).join(',')).join(' ')}/>
  return <svg className="lib-network" viewBox="0 0 400 238" aria-label="Mặt phẳng tọa độ" role="img">
    {id===121?<>{path(points.slice(0,2))}{path(points.slice(2))}</>:id===125?<>{path(matrix(s.hull),s.turn===1&&s.x!==undefined)}{path(matrix(s.row))}</>:id!==122&&path(points,true)}
    {points[number(s.i)]&&points[number(s.j)]&&path([points[number(s.i)],points[number(s.j)]])}
    {points.map((p,i)=>{const [x,y]=pos(p);return <g key={i}><circle cx={x} cy={y} r="5" fill={s.i===i||s.j===i?'#f59d0a':'var(--brand)'}/><text x={x} y={y-10}>{p.join(', ')}</text></g>})}
  </svg>
}

function Cells({data,old,name,s,letters=false,bars=false}:{data:unknown[];old?:unknown[];name:string;s:Frame['vars'];letters?:boolean;bars?:boolean}){
  const row=useRef<HTMLDivElement>(null)
  useEffect(()=>{
    const area=row.current
    const item=area?.querySelector<HTMLElement>('[data-current=true],[data-changed=true]')
    if(area&&item&&(item.offsetLeft<area.scrollLeft||item.offsetLeft+item.offsetWidth>area.scrollLeft+area.clientWidth))
      area.scrollLeft=item.offsetLeft-area.clientWidth/2
  },[s])
  const max=Math.max(1,...data.map(v=>Math.abs(number(v))))
  const indexes=['i','j','k','p','l','r','left','right','mid','low','high','slow','fast','lo','hi','head','pos','top']
  return <div className="lib-strip"><strong>{name}</strong><div className="lib-cells" ref={row}>
    {data.map((x,i)=>{
      const pointers=indexes.filter(k=>s[k]===i)
      const selected=number(s.left)>=0&&i>=number(s.left)&&i<=number(s.right)
      return <div key={i} data-current={!!pointers.length} data-changed={!!old&&old[i]!==x} data-negative={number(x)<0} data-selected={selected}>
        {bars&&<i style={{height:Math.max(2,Math.abs(number(x))*86/max)}}/>}
        <b>{letters?(x===-1?'│':String.fromCharCode(97+number(x))):value(x)}</b><small>{i}</small>
        <em>{pointers.join('·')}</em>
      </div>
    })}
  </div></div>
}

function Puzzle({frame:{vars:s},id,input}:Props){
  const n=input[0]
  if(id===41)return <div className="lib-rods">{matrix(s.rods).map((rod,i)=>
    <div key={i} data-hot={i+1===s.src||i+1===s.dst}>
      <small>{i+1}</small>
      {rod.map(disk=><b key={disk} style={{width:(28+70*disk/n)+'%'}}>{disk}</b>)}
    </div>)}</div>
  return <div className="lib-chess" style={{gridTemplateColumns:'repeat('+n+',1fr)'}}>
    {Array.from({length:n*n},(_,i)=>{
      const r=Math.floor(i/n), c=i%n
      return <div key={i} data-dark={(r+c)%2===1} data-current={s.row===r&&s.col===c}>
        {list(s.board)[r]===c?'♛':''}
      </div>
    })}
  </div>
}

export default function Diagram(props:Props){
  const {id,input,frame,prev}=props
  const s=frame.vars,old=prev?.vars
  const graph=(id>=75&&id<=102)||[53,54,56,57].includes(id)
  const geometry=id>=121&&id<=125
  const chars=id>=29&&id<=37
  const bits=id===73||id===74||id===126
  const tables=['dp','table','grid','board'].filter(k=>matrix(s[k]).length>0)
  const data=Object.entries(s).filter(([k,x])=>!['a','p' ].includes(k)&&Array.isArray(x)&&x.length>0&&x.every(v=>typeof v!=='object'))
  const a=Array.isArray(s.a)?s.a:input
  return <div className="lib-drawing">
    {graph?<Network {...props}/>:geometry?<Geometry {...props}/>:<>
      {frame.stack.length>1&&<div className="lib-call">{frame.stack.map((x,i)=><span key={i}>{x}</span>)}</div>}
      {bits&&<div className="lib-bits">{Object.entries(s).filter(([,x])=>typeof x==='number'&&x>=0).map(([k,x])=><div key={k}>{k} <code>{number(x).toString(2).padStart(10,'0')}</code></div>)}</div>}
      {id===41||id===42?<Puzzle {...props}/>:(!tables.length||a.length<=12)&&
        <Cells data={chars?input:a} old={old?list(old.a):undefined} name={chars?'Chuỗi':'a'} s={s} letters={chars} bars={id<=28||id===126}/>}
      {id===58&&<div className="lib-call">{list(s.nxt).map((v,i)=><span key={i}>{i} → {v===-1?'∅':v}</span>)}</div>}
    </>}
    {tables.slice(0,1).map(k=><div className="diagram-scroll" key={k}><b>{k}</b><UiTable embedded className="lib-grid"><tbody>
      {matrix(s[k]).map((row,i)=><tr key={i}>{row.map((x,j)=><td key={j} data-current={s.i===i&&s.j===j} data-changed={!!old&&matrix(old[k])[i]?.[j]!==x}>{x===1000000?'∞':value(x)}</td>)}</tr>)}
    </tbody></UiTable></div>)}
    {data.filter(([k])=>id!==42&&(!graph||['dist','q','order','ans','parent','color'].includes(k))).slice(0,3).map(([k,x])=>
      <Cells key={k} data={list(x)} name={k} old={old?list(old[k]):undefined} s={s}/>)}
  </div>
}
