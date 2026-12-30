import {Button as UiButton} from '@/components/ui/button'
import {Textarea as UiTextarea} from '@/components/ui/textarea'
import {Input as UiInput} from '@/components/ui/input'
import { useEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'
import { Brain, Bug, Code2, Maximize, Minimize, Pencil, Presentation, RotateCcw, Shapes } from 'lucide-react'
import { Controls, Source } from './Playback'
import TraceScene from './TraceScene'
import { nextQuestion, type Player, type Question, type Binding } from './traceModel'
import type { Trace } from './Visualize'
import './TraceStudio.css'

type Props={
  data:Trace;player:Player;input:string;code:string;active:boolean;busy:boolean;failure:string
  edit:()=>void;rerun:(s:string)=>void;children:ReactNode;error:ReactNode
}

export default function TraceStudio({data,player:p,input,code,active,busy,failure,edit,rerun,children,error}:Props){
  const [debug,setDebug]=useState(false)
  const [teaching,teach]=useState(false)
  const [full,maximize]=useState(false)
  const [mobileCode,showCode]=useState(false)
  const [raw,change]=useState(input)
  const [editing,setEditing]=useState(false)
  const [width,resize]=useState(65)
  const [binding,bind]=useState<Binding>({view:'auto',ref:'',cursor:'',mark:''})
  const [question,ask]=useState<Question>()
  const [choice,answer]=useState('')
  const [feedback,tell]=useState('')
  const panel=useRef<HTMLDivElement>(null),split=useRef<HTMLDivElement>(null)
  const output=data.states[p.at+1].output
  const setWidth=(x:number)=>resize(Math.max(38,Math.min(76,Math.round(x))))
  useEffect(()=>{
    const updated=()=>maximize(document.fullscreenElement===panel.current)
    document.addEventListener('fullscreenchange',updated)
    return ()=>document.removeEventListener('fullscreenchange',updated)
  },[])
  function fullscreen(){
    if(full){
      if(document.fullscreenElement===panel.current) void document.exitFullscreen()
      maximize(false)
    }else if(panel.current?.requestFullscreen) void panel.current.requestFullscreen().catch(()=>maximize(true))
    else maximize(true)
  }
  useEffect(()=>{
    if(!active)return
    function key(e:KeyboardEvent){
      if(e.key==='Escape'){teach(false);maximize(false);return}
      if(e.defaultPrevented||question||e.altKey||e.ctrlKey||e.metaKey||(e.target as Element)?.closest('input,textarea,select,[contenteditable=true]'))return
      if(e.key===' ' && (e.target as Element)?.closest('button,summary'))return
      if((e.target as Element)?.closest('[role=separator],[role=slider],[role=tablist],[role=menu]'))return
      if(e.key===' ')p.toggle()
      else if(e.key==='ArrowLeft'||e.key==='ArrowRight')p.seek(p.at+(e.key==='ArrowLeft'?-1:1))
      else return
      e.preventDefault()
    }
    window.addEventListener('keydown',key)
    return ()=>window.removeEventListener('keydown',key)
  },[active,question,p])
  function predict(){
    const q=nextQuestion(data,p.at)
    p.seek(q?q.at-1:p.at)
    tell(q?'':'Không còn bước để dự đoán. Hãy tua về đầu.')
    answer('');ask(q)
  }
  function reveal(value?:number){
    if(!question)return
    const a=question.answer, expected=question.branch?(a?'Đúng':'Sai'):String(a)
    tell(value===a?'Chính xác! Đáp án là '+expected+'.':(value===undefined?'':'Chưa đúng. ')+'Đáp án là '+expected+'.')
    p.seek(question.at)
    ask(undefined)
  }
  return <div ref={panel} className="tv-studio" data-full={full} data-teach={teaching}>
    <header className="tv-tools">
      {!teaching&&<div className="vz-switch">
        <UiButton variant="option" size="fit" aria-pressed={!debug} onClick={()=>setDebug(false)}><Shapes/>Mô phỏng</UiButton>
        <UiButton variant="option" size="fit" aria-pressed={debug} disabled={!!question} onClick={()=>setDebug(true)}><Bug/>Debug</UiButton>
      </div>}
      {!debug&&<>
        <UiButton variant="outline" size="default" className="btn" aria-pressed={teaching} onClick={()=>teach(!teaching)}><Presentation/>{teaching?'Hiện mã':'Giảng dạy'}</UiButton>
        <UiButton variant="outline" size="default" className="btn" disabled={!!question} onClick={predict}><Brain/>Dự đoán</UiButton>
      </>}
      {!teaching&&<>
        <UiButton variant="outline" size="default" className="btn" aria-expanded={editing} onClick={()=>{p.seek(p.at);setEditing(!editing)}}>Đầu vào</UiButton>
        <UiButton variant="outline" size="default" className="btn tv-edit" aria-label="Sửa mã và đầu vào" disabled={busy} onClick={edit}><Pencil/> Sửa mã<span> và đầu vào</span></UiButton>
      </>}
      <UiButton variant="outline" size="default" className="btn vz-icon" onClick={fullscreen} aria-label={full?'Thoát toàn màn hình':'Toàn màn hình'}
        title={full?'Thoát toàn màn hình':'Toàn màn hình'}>{full?<Minimize/>:<Maximize/>}</UiButton>
    </header>
    {editing&&!teaching&&<div className="tv-input card">
      <label className="field">Đầu vào mới<UiTextarea rows={2} maxLength={1024} value={raw} disabled={busy} onChange={e=>change(e.target.value)}/></label>
      <UiButton variant="default" size="default" className="btn primary" disabled={busy} onClick={()=>rerun(raw)}><RotateCcw/>{busy?'Đang chạy…':'Chạy lại'}</UiButton>
      {failure&&<span role="alert" className="error">{failure}</span>}
    </div>}
    {error}
    {data.manifest.compact_steps&&<div className="tv-grid-note">
      Bản ghi vượt 500 bước nên đã gom các bước trung gian. Bạn vẫn xem được các lần gọi và trả về từ hàm, cập nhật mảng và xuất kết quả. Hãy giảm đầu vào để xem từng bước.
    </div>}
    {data.manifest.compact_grid&&<div className="tv-grid-note">
      Bản ghi gọn cho lưới lớn · Giữ các bước nhập, cập nhật ô, thêm và lấy tọa độ, gọi hàm và xuất kết quả. Các bước trung gian vẫn được tính vào thống kê.
    </div>}
    {debug?children:<>
      {!teaching&&<UiButton variant="outline" size="default" className="btn tv-mobile" onClick={()=>showCode(!mobileCode)}><Code2/>{mobileCode?'Xem mô phỏng':'Xem mã nguồn'}</UiButton>}
      <div className="tv-split" ref={split} data-code={mobileCode&&!teaching} style={{'--tv-split':width+'%'} as CSSProperties}>
        <TraceScene {...{data,player:p,binding,bind,teaching}}/>
        {!teaching&&<>
          <div className="tv-divider" tabIndex={0} role="separator" aria-label="Thay đổi độ rộng mô phỏng" aria-orientation="vertical"
            aria-valuemin={38} aria-valuemax={76} aria-valuenow={width}
            onPointerDown={e=>e.currentTarget.setPointerCapture(e.pointerId)}
            onPointerMove={e=>{
              if(!e.currentTarget.hasPointerCapture(e.pointerId)||!split.current)return
              const r=split.current.getBoundingClientRect();setWidth((e.clientX-r.left)*100/r.width)
            }} onDoubleClick={()=>resize(65)} onKeyDown={e=>{
              if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();setWidth(width+(e.key==='ArrowLeft'?-3:3))}
            }}/>
          <aside className="tv-source"><Source player={p} code={code} lines={data.lines}/></aside>
        </>}
      </div>
      <div className="tv-bottom">
        <div className="tv-output"><span>Đầu ra</span><pre>{output||'Chưa có đầu ra'}</pre></div>
        {question?<form className="tv-question" onSubmit={ev=>{ev.preventDefault();if(choice.trim())reveal(Number(choice))}}>
          <b>{question.prompt}</b>
          {question.branch?[1,0].map(v=><UiButton variant="default" size="default" key={v} type="button" className="btn primary" onClick={()=>reveal(v)}>{v?'Đúng':'Sai'}</UiButton>):
          <><UiInput aria-label="Dự đoán giá trị" type="number" required autoFocus value={choice} onChange={ev=>answer(ev.target.value)}/>
            <UiButton variant="default" size="default" className="btn primary">Kiểm tra</UiButton></>}
          <UiButton variant="outline" size="default" type="button" className="btn" onClick={()=>reveal()}>Xem đáp án</UiButton>
        </form>:<>
          {feedback&&<div role="status" className="tv-feedback"><UiButton variant="link" size="fit" className="tv-link" onClick={()=>tell('')}>{feedback} ×</UiButton></div>}
          <Controls player={p}/>
        </>}
        <div className="tv-center tv-help">Space phát / dừng · ← → chuyển bước · Chọn biến để xem lịch sử</div>
      </div>
    </>}
  </div>
}
