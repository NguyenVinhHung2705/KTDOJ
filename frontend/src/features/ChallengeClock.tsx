import {Button as UiButton} from '@/components/ui/button'
import {Input as UiInput} from '@/components/ui/input'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { AlarmClock, ChevronDown, Pause, Play, RotateCcw, Timer, X } from 'lucide-react'
import './ChallengeClock.css'

type Mode = 'stopwatch' | 'timer'
type Clock = {mode:Mode; elapsed:number; started:number|null; duration:number}
const initial:Clock = {mode:'stopwatch', elapsed:0, started:null, duration:25*60}
const pad = (v:number)=>String(v).padStart(2,'0')
const parts = (seconds:number)=>[Math.floor(seconds/3600),Math.floor(seconds/60)%60,seconds%60].map(pad)

function restore(value:string|null):Clock {
  try {
    const c=JSON.parse(value||'null')
    if(c && ['stopwatch','timer'].includes(c.mode) && Number.isSafeInteger(c.elapsed) && c.elapsed>=0 &&
      (c.started===null || (Number.isSafeInteger(c.started)&&c.started>=0)) &&
      Number.isInteger(c.duration) && c.duration>0 && c.duration<360000)return c
  } catch { /* Ignore invalid local preferences. */ }
  return initial
}

function read(key:string){
  try {return restore(localStorage.getItem(key))}
  catch {return initial}
}

const elapsedAt=(clock:Clock,now:number)=>clock.elapsed+(clock.started===null?0:Math.max(0,now-clock.started))

export default function ChallengeClock({scope}:{scope:string}){
  const key=scope+':challenge'
  const [clock,setClock]=useState(()=>read(key))
  const [now,tick]=useState(()=>Date.now())
  const [open,show]=useState(false)
  const [mode,choose]=useState<Mode>(clock.mode)
  const [fields,edit]=useState(()=>parts(clock.duration))
  const box=useRef<HTMLDivElement>(null)
  const toggle=useRef<HTMLButtonElement>(null)
  const elapsed=elapsedAt(clock,now)
  const countdown=clock.mode==='timer'
  const done=countdown && elapsed>=clock.duration*1000
  const running=clock.started!==null&&!done
  const active=clock.started!==null||clock.elapsed>0
  const seconds=Math.floor(elapsed/1000)
  const display=parts(countdown?Math.max(0,clock.duration-seconds):seconds).join(':')
  const duration=Number(fields[0])*3600+Number(fields[1])*60+Number(fields[2])
  const valid=duration>0 && fields.every((s,i)=>/^\d{1,2}$/.test(s)&&Number(s)<(i===0?100:60))
  const same=mode===clock.mode&&(mode==='stopwatch'||duration===clock.duration)&&!done

  // Persist transitions, not ticks. Elapsed time remains correct after sleep or a tab refresh.
  function save(next:Clock){
    tick(Date.now())
    setClock(next)
    try{localStorage.setItem(key,JSON.stringify(next))}catch{ /* Works in memory if storage is blocked. */ }
  }
  useEffect(()=>{
    function sync(e:StorageEvent){
      if(e.key===key){setClock(restore(e.newValue));tick(Date.now())}
    }
    window.addEventListener('storage',sync)
    return ()=>window.removeEventListener('storage',sync)
  },[key])
  useEffect(()=>{
    if(!running)return
    const update=()=>tick(Date.now())
    const interval=window.setInterval(update,250)
    document.addEventListener('visibilitychange',update)
    return ()=>{clearInterval(interval);document.removeEventListener('visibilitychange',update)}
  },[running])
  useEffect(()=>{
    if(!open)return
    function close(e:Event){if(!box.current?.contains(e.target as Node))show(false)}
    function escape(e:KeyboardEvent){
      if(e.key==='Escape'){e.preventDefault();show(false);toggle.current?.focus()}
    }
    document.addEventListener('pointerdown',close)
    document.addEventListener('focusin',close)
    document.addEventListener('keydown',escape)
    return ()=>{
      document.removeEventListener('pointerdown',close)
      document.removeEventListener('focusin',close)
      document.removeEventListener('keydown',escape)
    }
  },[open])
  function toggleMenu(){
    if(!open){choose(clock.mode);edit(parts(clock.duration))}
    show(!open)
  }
  function pause(){
    save({...clock,elapsed:elapsedAt(clock,Date.now()),started:null})
  }
  function reset(){
    save({...clock,elapsed:0,started:null})
    show(false)
  }
  function start(e:FormEvent){
    e.preventDefault()
    if(mode==='timer'&&!valid)return
    if(same&&running)pause()
    else save({mode,duration:mode==='timer'?duration:clock.duration,elapsed:same?clock.elapsed:0,started:Date.now()})
    show(false)
    toggle.current?.focus()
  }
  const action=same&&active?(running?'Tạm dừng':'Tiếp tục'):mode==='timer'?'Bắt đầu đếm ngược':'Bắt đầu bấm giờ'
  const Icon=countdown?AlarmClock:Timer
  return <div className={'sd-clock'+(done?' is-done':running?' is-running':'')} ref={box}>
    <div className="sc-strip">
      {active&&!done&&<UiButton variant="embedded" size="embedded" type="button" aria-label={running?'Tạm dừng đồng hồ':'Tiếp tục đồng hồ'}
        onClick={()=>running?pause():save({...clock,started:Date.now()})}>{running?<Pause size={14}/>:<Play size={14}/>}</UiButton>}
      <UiButton variant="embedded" size="embedded" className="sc-toggle" ref={toggle} aria-label="Đồng hồ cá nhân" title="Đồng hồ cá nhân"
        aria-expanded={open} aria-haspopup="dialog" onClick={toggleMenu}>
        <Icon size={17}/><time role="timer" aria-label={countdown?'Đếm ngược':'Bấm giờ'}>{display}</time><ChevronDown size={13}/>
      </UiButton>
      {active&&<UiButton variant="embedded" size="embedded" aria-label="Đặt lại đồng hồ" title="Đặt lại" onClick={reset}><RotateCcw size={14}/></UiButton>}
    </div>
    {open&&<form className="sc-menu" role="dialog" aria-label="Chọn chế độ đồng hồ" onSubmit={start}>
      {done&&<small role="status">Hết giờ thử thách</small>}
      <div className="sc-modes">
        <UiButton variant="embedded" size="embedded" type="button" aria-pressed={mode==='stopwatch'} onClick={()=>choose('stopwatch')}><Timer/>Stopwatch</UiButton>
        <UiButton variant="embedded" size="embedded" type="button" aria-pressed={mode==='timer'} onClick={()=>choose('timer')}><AlarmClock/>Timer</UiButton>
      </div>
      {mode==='timer'&&<>
        <div className="sc-duration">
          {['Giờ','Phút','Giây'].map((label,i)=><label key={label}>{label}
            <UiInput type="text" inputMode="numeric" maxLength={2} value={fields[i]} onFocus={e=>e.target.select()}
              onChange={e=>{const value=e.target.value;if(/^\d{0,2}$/.test(value))edit(fields.map((s,k)=>k===i?value:s))}}
              onBlur={()=>edit(fields.map((s,k)=>k===i?pad(Number(s)):s))}/>
          </label>)}
        </div>
        <div className="sc-presets">{[5,15,25,45].map(m=><UiButton variant="embedded" size="embedded" type="button" key={m}
          aria-pressed={duration===m*60} onClick={()=>edit(parts(m*60))}>{m} phút</UiButton>)}</div>
        {!valid&&<small role="alert">Nhập từ 00:00:01 đến 99:59:59. Phút và giây tối đa là 59.</small>}
      </>}
      {active&&!done&&!same&&<small>Bắt đầu mới sẽ thay thế lượt đang tính.</small>}
      <UiButton variant="embedded" size="embedded" className="sc-start" type="submit" disabled={mode==='timer'&&!valid}>
        {same&&running?<Pause size={15}/>:<Play size={15}/>}{action}
      </UiButton>
      {active&&<UiButton variant="embedded" size="embedded" type="button" className="sc-reset" onClick={reset}><RotateCcw size={14}/>Đặt lại</UiButton>}
    </form>}
    {done&&!open&&<div role="status" className="sc-notice">
      <AlarmClock size={18}/>Hết giờ thử thách
      <UiButton variant="embedded" size="embedded" aria-label="Đóng thông báo hết giờ" onClick={reset}><X size={16}/></UiButton>
    </div>}
  </div>
}
