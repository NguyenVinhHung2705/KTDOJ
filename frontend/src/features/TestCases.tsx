import { Checkbox } from '@/components/ui/checkbox'
import {Button as UiButton} from '@/components/ui/button'
import {Textarea as UiTextarea} from '@/components/ui/textarea'
import {ask} from '@/components/Confirm'
import {useLayoutEffect, useRef, useState} from 'react'
import {CopyPlus, Play, Plus, RotateCcw, Trash2} from 'lucide-react'
import {bytes} from './useDraft'
import './TestCases.css'

const MAX_CUSTOM = 10
const LIMIT = 16384
export type Sample = {input:string; output:string}
export type TestCase = {id:string; name:string; input:string; expected?:string; sample?:Sample}
type Custom = {n:number; input:string; expected?:string}

export function invalidCase(test:TestCase){
  return [test.input,test.sample?'':test.expected??''].some(v=>bytes(v)>LIMIT || v.includes('\0'))
}

function restore(scope:string):Custom[]{
  try {
    const saved=sessionStorage.getItem(scope+':cases:v1')
    if(saved===null){
      const old=sessionStorage.getItem(scope+':stdin')
      return old?[{n:1,input:old}]:[]
    }
    const data=JSON.parse(saved)
    if(Array.isArray(data) && data.length<=MAX_CUSTOM &&
      data.every(c=>Number.isSafeInteger(c?.n)&&c.n>0 && c.n<Number.MAX_SAFE_INTEGER && typeof c.input==='string' &&
        (c.expected===undefined || typeof c.expected==='string')) &&
      new Set(data.map(c=>c.n)).size===data.length)return data
  }catch{ /* Session storage may be unavailable. */ }
  return []
}

export function useTestCases(scope:string, samples:Sample[], signedIn:boolean){
  const [custom,setCustom]=useState<Custom[]>(()=>{
    const initial=signedIn?restore(scope):[]
    return initial.length||samples.length?initial:[{n:1,input:''}]
  })
  const next=useRef(Math.max(0,...custom.map(c=>c.n))+1)
  const [edits,setEdits]=useState(()=>samples.map(s=>s.input))
  const [selection,choose]=useState(0)
  const [warning,warn]=useState('')
  const cases:TestCase[]=[
    ...samples.map((sample,i)=>({id:'s'+i,name:'Mẫu '+(i+1),sample,input:edits[i],
      expected:sample.input===edits[i]?sample.output:undefined})),
    ...custom.map(c=>({id:'c'+c.n,name:'Test '+c.n,input:c.input,expected:c.expected})),
  ]
  const active=cases[selection]
  const full=custom.length>=MAX_CUSTOM

  function persist(list:Custom[]){
    setCustom(list)
    if(!signedIn)return
    if(list.some(c=>bytes(c.input)>LIMIT||bytes(c.expected??'')>LIMIT)){
      warn('Có test vượt 16 KiB. Phiên này chưa lưu các thay đổi.')
      return
    }
    try{
      sessionStorage.setItem(scope+':cases:v1',JSON.stringify(list))
      sessionStorage.removeItem(scope+':stdin')
      warn('')
    }catch{warn('Không lưu được test. Hãy sao chép dữ liệu trước khi rời trang.')}
  }
  function add(copy=false){
    if(full)return
    const item:Custom={n:next.current++,input:copy?active.input:''}
    if(copy && !active.sample)item.expected=active.expected
    persist([...custom,item])
    choose(cases.length)
  }
  function edit(change:Partial<Pick<Custom,'input'|'expected'>>){
    if(active.sample){
      const value=change.input
      if(value!==undefined)setEdits(edits.map((s,i)=>i===selection?value:s))
    }else{
      persist(custom.map((c,i)=>i===selection-samples.length?{...c,...change}:c))
    }
  }
  async function remove(){
    if(active.sample || !await ask('Xóa '+active.name+' cùng dữ liệu đã nhập?'))return
    if(cases.length===1){
      persist([{n:next.current++,input:''}])
      return
    }
    persist(custom.filter((_,i)=>i!==selection-samples.length))
    choose(Math.min(selection,cases.length-2))
  }
  return {cases,active,selection,choose,add,remove,edit,full,warning}
}

export function TestStrip({children,selected}:{children:React.ReactNode;selected:string}){
  const ref=useRef<HTMLDivElement>(null)
  useLayoutEffect(()=>{
    const row=ref.current!
    const item=row.querySelector<HTMLElement>('[aria-pressed=true]')
    if(!item)return
    const follow=()=>{
      if(item.offsetLeft<row.scrollLeft || item.offsetLeft+item.offsetWidth>row.scrollLeft+row.clientWidth)
        row.scrollLeft=item.offsetLeft-(row.clientWidth-item.offsetWidth)/2
    }
    const observer=new ResizeObserver(follow)
    observer.observe(row)
    follow()
    return ()=>observer.disconnect()
  },[selected])
  return <div className="sd-samples" ref={ref}>{children}</div>
}

export function TestInputs({tests,runAll,blocked}:{tests:ReturnType<typeof useTestCases>;runAll:()=>void;blocked:boolean}){
  const {active,selection,cases,choose,add,remove,edit,full,warning}=tests
  const sample=active.sample
  const input=useRef<HTMLTextAreaElement>(null)
  const create=(copy:boolean)=>{
    add(copy)
    input.current?.focus()
  }
  return <div className="sd-inputs">
    <div className="tc-toolbar">
      <TestStrip selected={active.id}>
        {cases.map((c,i)=><UiButton variant="option" size="fit" key={c.id} aria-pressed={selection===i}
          onClick={()=>choose(i)}>{c.name}{c.sample&&c.input!==c.sample.input?' •':''}</UiButton>)}
      </TestStrip>
      <UiButton variant="ghost" size="icon" className="icon tc-add" title={full?'Tối đa 10 test tự nhập':'Thêm test'}
        aria-label="Thêm test" disabled={full} onClick={()=>create(false)}><Plus size={18}/></UiButton>
      <UiButton variant="ghost" size="icon" className="icon" title="Nhân bản test" aria-label="Nhân bản test" disabled={full||invalidCase(active)}
        onClick={()=>create(true)}><CopyPlus size={16}/></UiButton>
      {sample?<UiButton variant="ghost" size="icon" className="icon" title="Khôi phục mẫu" aria-label="Khôi phục mẫu" disabled={sample.input===active.input}
        onClick={async()=>{if(await ask('Khôi phục dữ liệu mẫu này?'))edit({input:sample.input})}}><RotateCcw size={15}/></UiButton>
        :<UiButton variant="ghost" size="icon" className="icon tc-delete" aria-label="Xóa test" title="Xóa test" onClick={remove}><Trash2 size={16}/></UiButton>}
    </div>
    <div className="tc-fields">
      <label>{!sample && active.expected!==undefined&&<small>Đầu vào</small>}
      <UiTextarea ref={input} value={active.input} className="code" spellCheck={false} aria-label="Dữ liệu chạy thử"
        placeholder="Nhập dữ liệu cho chương trình…" onChange={e=>edit({input:e.target.value})}/></label>
      {!sample && active.expected!==undefined&&<label><small>Đầu ra mong đợi</small><UiTextarea className="code" value={active.expected} spellCheck={false}
        aria-label="Đầu ra mong đợi" placeholder="Đầu ra mong đợi" onChange={e=>edit({expected:e.target.value})}/></label>}
    </div>
    <div className="tc-bottom">
      <small title="Giới hạn mỗi ô 16 KiB">{bytes(active.input).toLocaleString('vi-VN')} / 16.384 B</small>
      {!sample&&<label><Checkbox checked={active.expected!==undefined} onCheckedChange={async checked=>{
        if(checked===true)edit({expected:''})
        else if(!active.expected||await ask('Bỏ đầu ra mong đợi đã nhập?'))edit({expected:undefined})
      }}/>Đầu ra mong đợi</label>}
      {sample&&<small>Chạy thử không tính điểm</small>}
      {cases.length>1&&<UiButton variant="link" size="default" className="link" disabled={blocked}
        title="Chạy lần lượt các mẫu và test tự nhập. Mỗi test dùng một lượt chạy thử." onClick={runAll}>
        <Play size={16}/>Chạy tất cả ({cases.length})</UiButton>}
    </div>
    {full&&<small>Đã đủ 10 test tự nhập.</small>}
    {warning&&<small role="alert">{warning}</small>}
  </div>
}
