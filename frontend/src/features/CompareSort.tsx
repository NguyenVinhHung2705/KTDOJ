import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import {Input as UiInput} from '@/components/ui/input'
import {Button as UiButton} from '@/components/ui/button'
import { useMemo, useState } from 'react'
import { Shuffle } from 'lucide-react'
import { Controls, usePlayback } from './Playback'
import { Cells } from './TraceDiagrams'
import './TraceStudio.css'

const sorts={bubble:'Bubble Sort',quick:'Quick Sort',selection:'Selection Sort'}
type Sort=keyof typeof sorts
type SortStep={
  label:string;line:number;first:boolean;values:number[];comparisons:number;swaps:number
  marks:Record<string,string>;range?:[number,number];swap:boolean
}
export function sortTimeline(kind:Sort, input:number[]){
  const a=input.slice(), history:SortStep[]=[]
  let comparisons=0,swaps=0,range:[number,number]|undefined
  function add(label:string,marks:Record<string,string>={},swap=false){
    history.push({label,marks,swap,range,comparisons,swaps,line:1,first:true,values:a.slice()})
  }
  function less(i:number,j:number){
    comparisons++
    const yes=a[i]<a[j]
    add(`So sánh ${a[i]} < ${a[j]} · ${yes?'Đúng':'Sai'}`,{[i]:'read',[j]:'read'})
    return yes
  }
  function swap(i:number,j:number){
    if(i===j)return
    swaps++
    const t=a[i];a[i]=a[j];a[j]=t
    add(`Đổi chỗ vị trí ${i} và ${j}`,{[i]:'write',[j]:'write'},true)
  }
  function quick(l:number,r:number){
    if(l>=r)return
    range=[l,r]
    add('Chọn chốt cuối đoạn · '+a[r],{[r]:'cursor'})
    let pivot=l
    for(let i=l;i<r;i++)if(less(i,r))swap(i,pivot++)
    swap(pivot,r)
    quick(l,pivot-1);quick(pivot+1,r)
  }
  add('Cùng dữ liệu đầu vào')
  if(kind==='quick')quick(0,a.length-1)
  if(kind==='bubble')for(let r=a.length-1;r>0;r--){
    range=[0,r]
    let changed=false
    for(let i=0;i<r;i++)if(less(i+1,i)){
      swap(i,i+1)
      changed=true
    }
    if(!changed)break
  }
  if(kind==='selection')for(let i=0;i<a.length-1;i++){
    range=[i,a.length-1]
    let min=i
    for(let j=i+1;j<a.length;j++)if(less(j,min))min=j
    swap(i,min)
  }
  range=undefined
  add('Hoàn thành')
  return history
}

function Race({a,b,input}:{a:Sort;b:Sort;input:number[]}){
  const runs=useMemo(()=>[sortTimeline(a,input),sortTimeline(b,input)],[a,b,input])
  const p=usePlayback(runs[0].length>runs[1].length?runs[0]:runs[1],true)
  return <>
    <div className="tv-race">{runs.map((steps,i)=>{
      const at=Math.min(p.at,steps.length-1),s=steps[at]
      return <section className="tv-scene" key={i}>
        <div className="tv-flex"><h3>{sorts[i?b:a]}</h3><span>{at+1} / {steps.length}</span></div>
        <Cells items={s.values} old={steps[at-1]?.values} marks={s.marks} range={s.range} swap={s.swap}/>
        <div className="tv-explain">{s.label}</div>
        <div className="tv-totals"><span><b>{s.comparisons}</b> so sánh</span><span><b>{s.swaps}</b> đổi chỗ</span></div>
      </section>
    })}</div>
    <div className="tv-bottom"><Controls player={p}/>
      <small>Hai bên tiến cùng số bước. So sánh số phép toán trên dữ liệu này, mỗi lần đổi hai vị trí khác nhau tính một lần.</small>
    </div>
  </>
}

export default function CompareSort(){
  const [raw,set]=useState('8 3 5 2 7 4 6 1')
  const [pair,choose]=useState<Sort[]>(['bubble','quick'])
  const input=raw.trim().split(/[\s,]+/).map(Number)
  const invalid=!/^\s*-?\d+(?:(?:\s*,\s*|\s+)-?\d+)*\s*$/.test(raw)||input.length<2||input.length>14||input.some(v=>Math.abs(v)>999)
  return <div className="tv-studio">
    <div className="tv-input card">
      {pair.map((item,i)=><label className="field" key={i}>Thuật toán {i+1}
        <UiNativeSelect inline value={item} onChange={e=>{
          const next=e.target.value as Sort
          choose(pair.includes(next)?[...pair].reverse():pair.map((v,j)=>i===j?next:v))
        }}>{Object.entries(sorts).map(([key,name])=><option key={key} value={key}>{name}</option>)}</UiNativeSelect>
      </label>)}
      <label className="field">Mảng dùng chung<UiInput value={raw} onChange={e=>set(e.target.value)} maxLength={105}/></label>
      <UiButton variant="outline" size="default" className="btn" onClick={()=>set(Array.from({length:8},()=>Math.floor(Math.random()*90+10)).join(' '))}><Shuffle/>Ngẫu nhiên</UiButton>
    </div>
    {invalid?<div role="alert" className="error">Nhập 2–14 số nguyên từ −999 đến 999, cách nhau bằng khoảng trắng hoặc dấu phẩy.</div>:
      <Race key={pair.join()+raw} a={pair[0]} b={pair[1]} input={input}/>}
  </div>
}
