import { useRef, useState } from 'react'
import { CheckCircle2, LockKeyhole, Route, ArrowRight, BookOpen, RefreshCw } from 'lucide-react'
import { api, useApi, dateTime, type PageProps } from '../api/client'
import { Level, practiceOrder, type CatalogItem } from './Catalog'
import { names } from './Result'
import './Learn.css'

function OpenLessons({login}:{login:()=>void}){
  const {data,error,reload}=useApi<{items:CatalogItem[]}>('problems')
  const starters=new Map<string,CatalogItem>()
  for(const p of data?.items||[]){
    if(p.difficulty!=='Dễ')continue
    const old=starters.get(p.topic)
    if(!old||practiceOrder(p,old)<0)starters.set(p.topic,p)
  }
  const lessons=Array.from(starters.values()).sort(practiceOrder).slice(0,3)
  return <div className="learn-start">
    <section className="stack">
      <span className="learn-symbol"><Route size={25}/></span>
      <h1>Lộ trình học</h1>
      <p>Đọc thử một đề dễ hoặc đăng nhập để chọn mục tiêu, đánh giá đầu vào và lưu tiến độ học của bạn.</p>
      <div><button className="btn primary" onClick={login}>Đăng nhập để bắt đầu <ArrowRight size={16}/></button></div>
    </section>
    <section className="card stack">
      <h2>Bài tập làm quen</h2>
      {error?<div className="error">{error} <button className="link" onClick={reload}>Thử lại</button></div>:
        !data?<small>Đang tìm bài…</small>:lessons.map((p,i)=><a href={'#/problem/'+encodeURIComponent(p.code)} key={p.code} className="learn-sample">
          <b>{i+1}</b><span><small>{p.topic} · {p.points} điểm</small><strong>{p.title}</strong></span><ArrowRight size={17}/>
        </a>)}
      <a className="link" href="#/problems">Xem kho bài tập <ArrowRight size={15}/></a>
    </section>
  </div>
}

const feedback:Record<string,string>={strong:'Điểm mạnh',mixed:'Cần ôn lại',weak:'Cần luyện thêm'}
function Exercise({item:p}:{item:any}){
  return <a className="exercise" href={'#/problem/'+p.code}>
    <div><b>{p.title}</b>{p.reason&&<p>{p.reason}</p>}</div>
    <div className="row"><Level level={p.difficulty}/><small>{p.pending?'Đang chấm':names[p.verdict]||p.verdict||(p.excluded?'Cần nộp lại':'')}</small><ArrowRight size={15}/></div>
  </a>
}
export default function Learn({user,requireLogin}:PageProps){
  const {data:d,error,reload}=useApi(user?'learning':null)
  const [goal,set]=useState(''), [preview,show]=useState<any>(null)
  const [err,msg]=useState(''), [busy,lock]=useState(false)
  const [selected,choose]=useState<number|null>(null), [all,expand]=useState(false)
  const lesson=useRef<HTMLElement>(null)
  const openUnit=(id:number)=>{
    choose(id)
    requestAnimationFrame(()=>{
      lesson.current?.focus({preventScroll:true})
      lesson.current?.scrollIntoView({block:'start'})
    })
  }
  const send=async(action:string)=>{
    lock(true);msg('')
    try {
      const value=await api('learning',{action,goal:goal?Number(goal):null,token:preview?.token})
      show(action==='preview'?value:null)
      if(action!=='preview'){reload();choose(null);expand(false)}
    }catch(e){msg((e as Error).message);show(null)}finally{lock(false)}
  }
  if(!user)return <OpenLessons login={requireLogin}/>
  if(!d||d.issue)return <div className={d?.issue||error?'error':'empty'}>{d?.issue||error||'Đang tính tiến độ…'}
    {(error||d?.issue)&&<button className="link" onClick={reload}>Thử lại</button>}</div>
  const a=d.assessment
  const unit=(id:number)=>d.units.find((u:any)=>u.id===id)
  const topic=(id:number)=>unit(id)?.name||'Chủ đề '+id
  const plan=(all?d.units:d.plan.map(unit)).filter(Boolean)
  const current=plan.find((u:any)=>u.id===selected)||plan.find((u:any)=>!u.complete&&!u.blocked.length)||plan[0]
  const next=plan.find((u:any)=>!u.complete&&!u.issue&&!u.blocked.length)
  return <div className="stack">
    <div className="page-head"><div><h1>Lộ trình học</h1><p>{plan.filter((u:any)=>u.complete).length} / {plan.length} chủ đề đã hoàn thành</p></div>
      <button className="btn" onClick={reload}><RefreshCw size={16}/>Cập nhật</button></div>
    {next&&<div className="next-step learn-continue">
      <span><small>Chủ đề tiếp theo</small><b>{next.name}</b> · {next.solved}/{next.target} bài đã giải</span>
      <button className="btn" onClick={()=>openUnit(next.id)}>Vào học <ArrowRight size={15}/></button>
    </div>}
    <div className="split">
      <section className="card stack">
        <h2>Đánh giá đầu vào</h2>
        {!a.available?<p className="notice">Bộ đề chưa đủ bài.</p>:!a.started?<><p>Nộp {a.count} bài sau khi bắt đầu để đánh giá năng lực. Bạn cũng có thể chọn mục tiêu ngay.</p>
          <button className="btn" disabled={busy} onClick={()=>send('start')}>Bắt đầu đánh giá</button></>:<>
          {a.items.map((p:any)=><Exercise item={p} key={p.code}/>)}
          {a.finished?<small>Đã hoàn tất ngày {dateTime(a.finished)}{a.changed?' · Có kết quả thay đổi sau khi chấm lại.':''}</small>:
          <button className="btn" disabled={busy||!a.ready} onClick={()=>send('finish')}>Hoàn tất đánh giá</button>}</>}
      </section>
      <section className="card stack"><h2>Mục tiêu của bạn</h2>
        <select value={goal} aria-label="Mục tiêu" onChange={e=>{set(e.target.value);show(null)}}><option value="">Toàn bộ chủ đề</option>
          {d.units.map((u:any)=><option key={u.id} value={u.id}>{u.name}</option>)}</select>
        <p>Chọn mục tiêu để xem các chủ đề cần học trước.</p>
        <button className="btn primary" disabled={busy} onClick={()=>send('preview')}><Route size={17}/>Xem trước lộ trình</button>
        {d.history.length>0&&<details><summary>Lịch sử lộ trình</summary>{d.history.map((h:any)=><p key={h.id}>{dateTime(h.created)} · {h.topics.map(topic).join(' → ')}</p>)}</details>}
      </section>
    </div>
    {err&&<div className="error">{err}</div>}
    {preview&&<section className="card stack"><h2>Đề xuất điều chỉnh</h2>
      {preview.steps.map((s:any)=><div className="row between" key={s.topic}>
        <b>{s.from&&s.from!==s.to?s.from+' → ':''}{s.to}. {topic(s.topic)}{s.problem?' · '+s.problem.title:''}</b><small>{s.reason}</small>
      </div>)}
      {!!preview.removed.length&&<p>Tạm bỏ khỏi lộ trình · {preview.removed.map(topic).join(', ')}</p>}
      <div className="row"><button className="btn primary" disabled={!preview.changed||busy} onClick={()=>send('apply')}>{preview.changed?'Áp dụng lộ trình':'Lộ trình vẫn phù hợp'}</button>
        <button className="btn" onClick={()=>show(null)}>Đóng</button></div>
    </section>}
    <div className="columns reverse">
      <aside className="card stack"><div className="tabs"><button className={all?'':'active'} onClick={()=>expand(false)}>Lộ trình</button>
        <button className={all?'active':''} onClick={()=>expand(true)}>Tất cả</button></div>
        {plan.map((u:any,i:number)=><button key={u.id} onClick={()=>openUnit(u.id)} aria-pressed={u===current} className={'unit '+(u===current?'selected':'')}>
          {u.complete?<CheckCircle2 size={17}/>:u.blocked.length?<LockKeyhole size={16}/>:<b>{i+1}</b>}{u.name}<small>{u.solved}/{u.total}</small>
        </button>)}
      </aside>
      {current&&<section ref={lesson} tabIndex={-1} aria-label={current.name} className="card stack learn-lesson">
        <div className="row between"><h2 className="row"><BookOpen size={19}/>{current.name}</h2><span className="badge">{current.complete?'Hoàn thành':feedback[current.strength]||'Chưa đủ dữ liệu'}</span></div>
        {current.issue?<p className="error">{current.issue}</p>:<>
        <p>{current.solved} bài đã giải · Mục tiêu {current.target} bài · {current.mastery==null?'Cần '+current.minimum+' bài có kết quả để đánh giá':'Thành thạo '+current.mastery+'%'}</p>
        <progress max={current.target} value={current.solved}/>
        {current.blocked.length?<div className="notice">Cần hoàn thành {current.blocked.map(topic).join(' → ')}</div>:<>
          <div className="prose">{current.lesson}</div>
          {current.problems.map((p:any)=><Exercise item={p} key={p.code}/>)}
        </>}</>}
      </section>}
    </div>
    {!!d.suggestions.length&&<section className="card stack"><h2>Bài nên luyện tiếp</h2>{d.suggestions.map((p:any)=><Exercise item={p} key={p.code}/>)}</section>}
  </div>
}
