import { Badge as UiBadge } from '@/components/ui/badge'
import {Button as UiButton} from '@/components/ui/button'
import {useEffect, useRef, useState} from 'react'
import {Check, CircleAlert, Play, Square, Terminal} from 'lucide-react'
import {api} from '../api/client'
import {advice, names, Verdict} from './Result'
import {TestStrip, type TestCase} from './TestCases'
import type {Compiler as Language} from './languages'

type Code = {language:Language; source:string; filename:string; problem:string; entry:string|null; expected_user:number}
type Output = {state?:string; frozen?:boolean; verdict?:string; seconds?:number; memory?:number; output?:string}
type Attempt = {test:TestCase; id?:number; data?:Output; error?:string}
type Batch = {code:Code; attempts:Attempt[]}
const waiting = (data?:Output)=>!data || (!data.frozen && ['QU','P','G'].includes(data.state??''))
const normalize = (s:string)=>s.replace(/\r\n?/g,'\n').replace(/\n$/,'')
const matches = ({test,data}:Attempt)=>data?.verdict==='RUN' && !data.frozen && test.expected!==undefined
  ? normalize(data.output??'')===normalize(test.expected) : undefined

// Every case is an independent preview. Reuse the token only for a retry of the same pending request.
export function usePreviews(){
  const [batch,setBatch]=useState<Batch|null>(null)
  const [running,setRunning]=useState(false)
  const [index,select]=useState(0)
  const [step,advance]=useState(0)
  const [stopping,setStopping]=useState(false)
  const active=useRef(false)
  const stop=useRef(false)
  const live=useRef(true)
  const last=useRef({key:'',token:''})
  useEffect(()=>{live.current=true;return ()=>{live.current=false;stop.current=true}},[])

  async function play(code:Code,cases:TestCase[],selected=0,retry?:number){
    if(active.current)return
    const attempts:Attempt[]=retry!==undefined && batch?batch.attempts.slice():cases.map(test=>({test}))
    const start=retry??0
    const publish=()=>{if(live.current)setBatch({code,attempts:[...attempts]})}
    active.current=true
    stop.current=false
    setRunning(true);setStopping(false);select(selected);advance(start)
    publish()
    try{
      for(let i=start;i<attempts.length && live.current && !stop.current;i++){
        const {test}=attempts[i]
        let id=attempts[i].id
        advance(i)
        attempts[i]={test,id}
        publish()
        try{
          if(!id){
            const payload={...code,preview:true,stdin:test.input}
            const key=test.id+JSON.stringify(payload)
            if(last.current.key!==key)last.current={key,token:crypto.randomUUID()}
            const result=await api('submit',{...payload,token:last.current.token},AbortSignal.timeout?.(25000))
            if(!Number.isSafeInteger(result.id)||result.id<=0)throw Error('Chưa nhận được mã lượt thử.')
            id=result.id
            last.current={key:'',token:''}
            attempts[i]={test,id}
            publish()
          }
          const deadline=Date.now()+90000
          while(live.current){
            const data=await api<Output>('submissions/'+id,undefined,AbortSignal.timeout?.(15000))
            if(!data.frozen && !data.state)throw Error('Chưa đọc được trạng thái lượt thử.')
            attempts[i]={test,id,data}
            publish()
            if(!waiting(data))break
            if(Date.now()>deadline)throw Error('Máy chấm vẫn đang xử lý. Hãy tải lại kết quả.')
            await new Promise(resolve=>setTimeout(resolve,1000))
          }
          const data=attempts[i].data
          if(retry!==undefined || data?.frozen || data?.verdict==='CE' || data?.verdict==='IE'){
            if(live.current)select(i)
            break
          }
        }catch(e){
          const error=e instanceof TypeError || (e as Error).name==='TimeoutError'
            ? 'Chưa nhận được phản hồi từ máy chấm.' : (e as Error).message
          attempts[i]={test,id,error}
          if(live.current)select(i)
          publish()
          break
        }
      }
    }finally{
      active.current=false
      if(live.current)setRunning(false)
    }
  }
  function halt(){stop.current=true;setStopping(true)}
  function retry(){
    if(batch)play(batch.code,batch.attempts.map(a=>a.test),index,index)
  }
  return {batch,running,index,select,step,play,halt,stopping,retry}
}

export function PreviewResults({preview,cases,current,language,source,choose,edit,run,disabled,submitLabel}:{
  preview:ReturnType<typeof usePreviews>;cases:TestCase[];current:TestCase;language:Language;source:string;choose:(index:number)=>void
  edit:()=>void;run:()=>void;disabled:boolean;submitLabel:string
}){
  const {batch,running,index,select,step,halt,stopping,retry}=preview
  if(!batch)return <div className="sd-empty"><Terminal size={24}/>
    <b>Chưa có kết quả chạy thử</b><small>Kiểm tra đầu ra với dữ liệu đang chọn. Lần chạy này không tính điểm.</small>
    <UiButton variant="outline" size="default" className="btn" disabled={disabled} onClick={run}><Play size={15}/>Chạy {current.name}</UiButton>
  </div>
  const {attempts,code}=batch
  const item=attempts[index]
  const {id,test,data,error}=item
  const now=cases.find(c=>c.id===test.id)
  const multi=attempts.length>1
  const stale=code.language!==language || code.source!==source || now?.input!==test.input ||
    now?.expected!==test.expected || (!multi && current.id!==test.id)
  const allMatched=attempts.every(a=>{
    const original=cases.find(c=>c.id===a.test.id)
    return original&&original.input===a.test.input&&original.expected===a.test.expected&&matches(a)===true
  })
  const match=matches(item)
  const pending=running&&index===step
  const verdict=(a:Attempt,i:number)=>a.error?'Lỗi':a.data?.frozen?'Đóng băng':
    waiting(a.data)?(running?(i===step?'Đang chạy':'Đang đợi'):'Chưa chạy'):
    matches(a)===true?'Khớp':matches(a)===false?'Khác':a.data?.verdict
  return <div className="sd-preview" aria-live="polite">
    {multi&&<>
      <div className="tc-toolbar">
        <TestStrip selected={test.id}>
          {attempts.map((a,i)=><UiButton variant="option" size="fit" key={a.test.id} aria-pressed={i===index} data-match={matches(a)}
            onClick={()=>{
              select(i)
              const currentIndex=cases.findIndex(c=>c.id===a.test.id)
              if(currentIndex>=0)choose(currentIndex)
            }}
            title={verdict(a,i)}>{a.test.name} <small>{verdict(a,i)}</small></UiButton>)}
        </TestStrip>
        {running&&step<attempts.length-1&&<UiButton variant="link" size="default" className="link" onClick={halt} disabled={stopping}>
          <Square size={12}/>{stopping?'Đang dừng':'Dừng'}</UiButton>}
      </div>
      {running&&<small>{stopping?'Dừng sau lượt hiện tại':'Đang chạy '+(step+1)+' / '+attempts.length}</small>}
      {!running && step<attempts.length-1 && <small>Đã dừng sau {step+1} / {attempts.length} lượt. Các test còn lại chưa gửi.</small>}
    </>}
    <div className="row between">
      <b>{test.name}</b>
      {id&&<a className="link" href={'#/submission/'+id}>Chạy thử #{id}</a>}
      {data?.frozen?<b>Cuộc thi đang đóng băng kết quả.</b>:data?<Verdict item={data}/>:!error&&
        <small>{pending?'Đang chờ máy chấm…':running?'Chờ đến lượt':'Chưa chạy'}</small>}
    </div>
    {error&&<div className="error">{error} {id&&!running&&<UiButton variant="link" size="default" className="link" onClick={retry}>Thử tải lại</UiButton>}</div>}
    {stale&&<p className="sd-stale">Mã hoặc dữ liệu thử đã thay đổi. <UiButton variant="link" size="default" className="link" disabled={running||disabled} onClick={run}>Chạy lại mẫu đang chọn</UiButton></p>}
    {data&&!data.frozen&&!waiting(data)&&<>
      <div className="row"><small>{code.language}</small>
        {data.seconds!=null&&<small>{data.seconds.toFixed(3)} s</small>}
        {data.memory!=null&&<small>{data.memory} KiB</small>}
        {match!==undefined&&<UiBadge variant="ghost" className={'badge '+(match?'level0':'level1')}>
          {match?<Check size={13}/>:<CircleAlert size={13}/>}{match?'Khớp':'Khác'} {test.sample?'đáp án mẫu':'kỳ vọng'}</UiBadge>}
      </div>
      <div className="sd-outputs">
        <div><small>{data.verdict==='RUN'?'Đầu ra':'Phản hồi máy chấm'}</small><pre>{data.output||'(Không có dữ liệu ra)'}</pre></div>
        {test.expected!==undefined&&<div><small>{test.sample?'Đáp án mẫu':'Đầu ra mong đợi'}</small><pre>{test.expected||'(Trống)'}</pre></div>}
      </div>
      <details><summary>Đầu vào đã chạy</summary><pre>{test.input||'(Trống)'}</pre></details>
      {!stale&&!running&&(match===false||advice[data.verdict||''])&&<div className="preview-help">
        <span>{match===false?'So sánh hai đầu ra và kiểm tra lại dữ liệu đầu vào.':<><b>{names[data.verdict!]}</b> · {advice[data.verdict!]}</>}</span>
        <UiButton variant="link" size="default" className="link" onClick={edit}>Sửa mã</UiButton>
      </div>}
      {!stale&&!running&&!disabled&&allMatched&&<div className="preview-help passed">
        <span>{attempts.length===1?'Kết quả chạy thử đã khớp.':'Kết quả khớp cả '+attempts.length+' bộ dữ liệu.'} Chọn <b>{submitLabel}</b> để chấm điểm với bộ test chính thức.</span>
      </div>}
    </>}
  </div>
}
