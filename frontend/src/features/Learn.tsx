import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Progress } from '@/components/ui/progress'
import {Modal} from '@/components/Modal'
import {Button as UiButton} from '@/components/ui/button'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import {
  ArrowRight, BookOpen, Check, ChevronDown, ChevronRight, CircleCheck, CircleDashed, ClipboardList,
  Clock3, Flag, History, Layers, LockKeyhole, RefreshCw, Route, Target, TriangleAlert, X,
} from 'lucide-react'
import { Pending } from '../Feedback'
import { api, useApi, dateTime, type PageProps } from '../api/client'
import { Level, practiceOrder, type CatalogItem } from './Catalog'
import { names } from './Result'
import { LearnStairs } from './LearnStairs'
import './Learn.css'

type Problem = {
  code:string; title:string; difficulty:string; topic:number; verdict:string|null
  pending:boolean; excluded:boolean; reason?:string
}
type Unit = {
  id:number; name:string; complete:boolean; solved:number; attempted:number; total:number; minimum:number; target:number
  blocked:number[]; lesson:string|null; issue:string; problems:Problem[]
  mastery:number|null; strength:'strong'|'mixed'|'weak'|null
}
type Assessment = {
  available:boolean; started:string|null; finished:string|null; ready:boolean; changed:boolean
  count:number; items:Problem[]
}
type Course = {
  units:Unit[]; plan:number[]; suggestions:Problem[]; assessment:Assessment; version:string; issue?:string
  history:{id:number; created:string; version:string; goal:number|null; topics:number[]}[]
}
type Preview = {
  token:string; changed:boolean; removed:number[]
  steps:{topic:number; from:number|null; to:number; problem:Problem|null; reason:string}[]
}
type Action = 'start'|'finish'|'preview'|'apply'
const feedback={strong:'Điểm mạnh',mixed:'Cần ôn lại',weak:'Cần luyện thêm'}
const link=(code:string)=>'#/problem/'+encodeURIComponent(code)
const available=(u:Unit)=>!u.complete&&!u.blocked.length&&!u.issue

function TopicMenu({name,children}:{name:string;children:ReactNode}){
  const [open,toggle]=useState(false)
  const trigger=useRef<HTMLButtonElement>(null)
  return <aside className="lr-nav" onKeyDown={event=>{
    if(open&&event.key==='Escape'){toggle(false);trigger.current?.focus()}
  }}>
    <UiButton variant="ghost" size="fit" ref={trigger} className="lr-trigger" aria-expanded={open} aria-controls="learning-topics"
      onClick={()=>toggle(!open)}><Layers size={18}/><span>{name}</span><ChevronDown size={18}/></UiButton>
    <div className="lr-options" id="learning-topics" data-open={open} onClick={event=>{
      if((event.target as Element).closest('.lr-choice'))toggle(false)
    }}>{children}</div>
  </aside>
}

function focusLesson(){
  requestAnimationFrame(()=>{
    const panel=document.getElementById('learning-lesson')
    panel?.focus({preventScroll:true})
    if(panel&&panel.getBoundingClientRect().top<0)panel.scrollIntoView({block:'start'})
  })
}

function OpenLessons({login}:{login:()=>void}){
  const {data,error,reload}=useApi<{items:CatalogItem[]}>('problems')
  const [choice,setSelected]=useState<string|null>(history.state?.practiceTopic??null)
  const topics=new Map<string,CatalogItem[]>()
  for(const item of [...(data?.items||[])].sort(practiceOrder)){
    if(!topics.has(item.topic))topics.set(item.topic,[])
    topics.get(item.topic)!.push(item)
  }
  const samples=[...topics.values()].map(items=>items[0]).filter(p=>p.difficulty==='Dễ').slice(0,3)
  const selected=choice&&topics.has(choice)?choice:null
  const topicNames=[...topics.keys()]
  const nextTopic=topicNames[selected===null?0:topicNames.indexOf(selected)+1]
  const exercises=selected===null?samples:topics.get(selected)??[]
  const title=selected??'Bài tập làm quen'
  function select(value:string|null){
    history.replaceState({...history.state,practiceTopic:value},'')
    setSelected(value)
    focusLesson()
  }
  return <div className="lr lr-guest">
    <section className="lr-hero">
      <div className="lr-intro">
        <h1>Lộ trình học</h1>
        <p>Thử sức với các bài nhập môn. Đăng nhập để đánh giá đầu vào, chọn mục tiêu và theo dõi tiến độ từng chủ đề.</p>
        <div className="row">
          <UiButton variant="default" size="default" className="btn primary" onClick={login}>Đăng nhập để bắt đầu <ArrowRight size={17}/></UiButton>
          <UiButton asChild variant="outline"><a className="btn" href="#/problems">Kho bài tập</a></UiButton>
        </div>
      </div>
      <LearnStairs/>
    </section>
    {error||!data?<Pending label="Đang tìm bài…" error={error} retry={reload}/>:<div className="lr-grid">
      <TopicMenu name="Chọn chủ đề">
        <h2 className="lr-nav-title">Chủ đề luyện tập</h2>
        <div className="lr-list">
          <UiButton variant="option" size="fit" className="lr-choice" aria-pressed={selected===null} onClick={()=>select(null)}>
            <Flag size={17}/>Làm quen<small>{samples.length}</small>
          </UiButton>
          {[...topics].map(([name,items])=><UiButton variant="option" size="fit" className="lr-choice" key={name}
            aria-pressed={selected===name} onClick={()=>select(name)}>
            <BookOpen size={16}/>{name}<small>{items.length}</small>
          </UiButton>)}
        </div>
      </TopicMenu>
      <section className="lr-panel" tabIndex={-1} id="learning-lesson" aria-label={title}>
        <div className="lr-section-heading"><h2>{title}</h2><small>{exercises.length} bài</small></div>
        {exercises.length?exercises.map((p,i)=><a key={p.code} href={link(p.code)} className="lr-row learn-sample">
          <span className="lr-index">{i+1}</span>
          <div><b>{p.title}</b><small>{p.topic}</small></div>
          <Level level={p.difficulty}/><span className="lr-points">{p.points} điểm</span><ChevronRight size={18}/>
        </a>):<p className="lr-text">Chưa có bài làm quen. Hãy chọn một chủ đề khác hoặc mở kho bài tập.</p>}
        <div className="lr-foot">{nextTopic?
          <UiButton variant="link" size="default" className="link" onClick={()=>select(nextTopic)}>Tiếp theo · {nextTopic} <ArrowRight size={16}/></UiButton>:
          <a className="link" href="#/problems">Xem kho bài tập <ArrowRight size={16}/></a>}
        </div>
      </section>
    </div>}
  </div>
}

function Exercise({item:p,topic}:{item:Problem;topic?:string}){
  const solved=!p.pending&&p.verdict==='AC'
  const verdict=p.pending?'Đang chấm':p.verdict?names[p.verdict]||p.verdict:p.excluded?'Cần nộp lại':'Chưa làm'
  const Icon=p.pending?Clock3:solved?CircleCheck:CircleDashed
  return <a className="lr-row" href={link(p.code)} data-state={solved?'done':p.verdict&&!p.pending?'retry':'new'}>
    <Icon className="lr-icon" size={19}/>
    <div><b>{p.title}</b>{p.reason&&<small>{topic&&<strong>{topic} · </strong>}{p.reason}</small>}</div>
    <Level level={p.difficulty}/><span className="lr-verdict">{verdict}</span><ChevronRight size={17}/>
  </a>
}

function AssessmentPanel({assessment:a,busy,send}:{assessment:Assessment;busy:boolean;send:(action:Action)=>void}){
  if(!a.available)return <p className="notice">Bộ đề chưa đủ bài. Bạn vẫn có thể chọn mục tiêu và học theo chủ đề.</p>
  if(!a.started)return <>
    <p>Nộp {a.count} bài sau khi bắt đầu để đánh giá năng lực. Bạn có thể quay lại hoàn tất khi tất cả bài đã có kết quả chấm.</p>
    <UiButton variant="default" size="default" className="btn primary" disabled={busy} onClick={()=>send('start')}>{busy?'Đang bắt đầu…':'Bắt đầu đánh giá'}</UiButton>
  </>
  return <>
    <p>{a.items.filter(p=>p.verdict&&!p.pending).length}/{a.items.length} bài đã có kết quả</p>
    <div>{a.items.map(p=><Exercise key={p.code} item={p}/>)}</div>
    {a.finished?<p className="notice success">Đã hoàn tất ngày {dateTime(a.finished)}. {a.changed&&'Có kết quả thay đổi sau khi chấm lại.'}</p>:<>
      {!a.ready&&<small>Hãy nộp các bài còn thiếu và chờ chấm xong để hoàn tất đánh giá.</small>}
      <UiButton variant="default" size="default" className="btn primary" disabled={!a.ready||busy} onClick={()=>send('finish')}>{busy?'Đang lưu…':'Hoàn tất đánh giá'}</UiButton>
    </>}
  </>
}

function CourseDialog({mode,course,topic,close,refresh}:{
  mode:'goal'|'assessment';course:Course;topic:(id:number)=>string;close:()=>void;refresh:(action:Action,data:Course)=>void
}){
  const latest=course.history[0]
  const [goal,setGoal]=useState(latest?.version===course.version&&latest.goal&&course.units.some(u=>u.id===latest.goal)?String(latest.goal):'')
  const [preview,show]=useState<Preview|null>(null)
  const [error,warn]=useState('')
  const [busy,lock]=useState(false)
  const send=async(action:Action)=>{
    if(busy)return
    lock(true);warn('')
    try{
      const payload={action,goal:goal?Number(goal):null,token:preview?.token}
      if(action==='preview')show(await api<Preview>('learning',payload))
      else refresh(action,await api<Course>('learning',payload))
    }catch(e){warn((e as Error).message);show(null)}
    finally{lock(false)}
  }
  return <Modal className="lr-dialog" title={mode==='goal'?'Mục tiêu của bạn':'Đánh giá đầu vào'} close={close} busy={busy}>
    <div className="lr-section-heading">
      <h2 id="learning-dialog-title">{mode==='goal'?'Mục tiêu của bạn':'Đánh giá đầu vào'}</h2>
      <UiButton variant="ghost" size="icon" className="icon" aria-label="Đóng" disabled={busy} onClick={close}><X size={19}/></UiButton>
    </div>
    <div className="lr-dialog-body stack" aria-busy={busy}>
      {mode==='assessment'?<AssessmentPanel assessment={course.assessment} busy={busy} send={send}/>:<>
        <label className="field">Mục tiêu
          <UiNativeSelect inline value={goal} disabled={busy} onChange={e=>{setGoal(e.target.value);show(null);warn('')}}>
            <option value="">Toàn bộ chủ đề</option>
            {course.units.map(u=><option key={u.id} value={u.id}>{u.name}</option>)}
          </UiNativeSelect>
        </label>
        {!preview?<>
          <p>Chọn đích đến để xem thứ tự các chủ đề cần học. Lộ trình chỉ thay đổi sau khi bạn xác nhận.</p>
          <UiButton variant="default" size="default" className="btn primary" disabled={busy} onClick={()=>send('preview')}><Route size={17}/>{busy?'Đang tính…':'Xem trước lộ trình'}</UiButton>
        </>:<>
          <h3 role="status">Đề xuất điều chỉnh</h3>
          <ol className="lr-steps">
            {preview.steps.map(s=><li key={s.topic}>
              <span className="lr-index">{s.to}</span>
              <div><b>{topic(s.topic)}</b>{s.from&&s.from!==s.to&&<small>Trước đây ở bước {s.from}</small>}
                <p>{s.reason}</p>{s.problem&&<small>Bài gợi ý · {s.problem.title}</small>}
              </div>
            </li>)}
          </ol>
          {!!preview.removed.length&&<p className="notice">Tạm bỏ khỏi lộ trình · {preview.removed.map(topic).join(', ')}</p>}
          <UiButton variant="default" size="default" className="btn primary" disabled={busy||!preview.changed} onClick={()=>send('apply')}>
            {busy?'Đang áp dụng…':preview.changed?'Áp dụng lộ trình':'Lộ trình vẫn phù hợp'}
          </UiButton>
        </>}
        {!!course.history.length&&<details><summary><History size={16}/> Lịch sử lộ trình</summary>
          {course.history.map(h=><p key={h.id}><small>{dateTime(h.created)}</small><br/>{h.topics.map(topic).join(' → ')}</p>)}
        </details>}
      </>}
      {error&&<div role="alert" className="error">{error}</div>}
    </div>
  </Modal>
}

function UnitView({unit,topic,select,next,suggestion}:{
  unit:Unit;topic:(id:number)=>string;select:(id:number)=>void;next?:Unit;suggestion?:Problem
}){
  const locked=!!unit.blocked.length
  const unfinished=unit.problems.filter(p=>!p.pending&&p.verdict!=='AC')
  const recommended=suggestion??unfinished.find(p=>p.verdict)??unfinished[0]
  const remaining=Math.max(0,unit.minimum-unit.attempted)
  return <section className="lr-panel lr-lesson" id="learning-lesson" aria-label={unit.name} tabIndex={-1}>
    <div className="lr-hero">
      <div className="lr-intro">
        <div className="lr-state" data-complete={unit.complete}>
          {unit.issue?<><TriangleAlert size={16}/>Tạm thời chưa có bài học</>:locked?<><LockKeyhole size={16}/>Chưa mở khóa</>:
            unit.complete?<><CircleCheck size={17}/>Hoàn thành</>:<><BookOpen size={17}/>{unit.attempted?'Đang học':'Sẵn sàng học'}</>}
        </div>
        <h2>{unit.name}</h2>
        {!unit.issue&&!locked&&<>
          <p>Đã giải <b>{unit.solved}</b> bài · Mục tiêu <b>{unit.target}</b> bài</p>
          <Progress value={Math.min(unit.solved,unit.target)} max={unit.target} aria-label="Tiến độ chủ đề"/>
          {unit.complete&&next?<UiButton variant="default" size="default" className="btn primary" onClick={()=>select(next.id)}>Chủ đề tiếp theo <ArrowRight size={16}/></UiButton>:
            recommended?<UiButton asChild variant="default"><a href={link(recommended.code)} className="btn primary">
              {unit.complete?'Luyện thêm':recommended.verdict?'Làm lại':unit.solved?'Làm tiếp':'Bắt đầu'} · {recommended.title}<ArrowRight size={16}/>
            </a></UiButton>:null}
        </>}
      </div>
      <LearnStairs/>
    </div>
    {unit.issue?<div className="lr-text"><p className="error">{unit.issue}</p></div>:locked?
      <div className="lr-text stack">
        <h3>Chủ đề cần hoàn thành trước</h3>
        {unit.blocked.map(id=><UiButton variant="ghost" size="fit" key={id} className="lr-prerequisite" onClick={()=>select(id)}>
          <BookOpen size={17}/>{topic(id)}<ChevronRight size={16}/>
        </UiButton>)}
      </div>:<>
      <div className="lr-text">
        <h3><BookOpen size={17}/> Kiến thức trọng tâm</h3>
        <div className="prose">{unit.lesson}</div>
      </div>
      <div className="lr-section-heading">
        <h3>Bài tập thực hành</h3>
        <small>{unit.mastery==null?'Cần thêm '+remaining+' bài có kết quả để đánh giá':
          (unit.strength?feedback[unit.strength]+' · ':'')+'Thành thạo '+unit.mastery+'%'}</small>
      </div>
      {unit.problems.map(p=><Exercise item={suggestion?.code===p.code?suggestion:p} key={p.code}/>)}
      {!unit.problems.length&&<p className="lr-text">Chủ đề này chưa có bài tập.</p>}
    </>}
  </section>
}

function Workspace({course,refresh,userId}:{course:Course;refresh:()=>void;userId:number}){
  const [d,setCourse]=useState(course)
  useEffect(()=>setCourse(course),[course])
  const saved=history.state?.learning
  const restore=saved?.userId===userId&&saved.version===d.version
  const [selected,choose]=useState<number|null>(restore?saved.id:null)
  const [all,expand]=useState<boolean>(restore?saved.all:false)
  const [mode,setMode]=useState<'goal'|'assessment'|null>(null)
  const [notice,note]=useState('')
  const units=new Map(d.units.map(u=>[u.id,u]))
  const topic=(id:number)=>units.get(id)?.name||'Chủ đề '+id
  const plan=d.plan.map(id=>units.get(id)).filter((u):u is Unit=>!!u)
  const completed=plan.filter(u=>u.complete).length
  const list=all?d.units:plan
  const next=list.find(available)
  const current=list.find(u=>u.id===selected)??next??list[0]
  const others=d.suggestions.filter(p=>p.topic!==current?.id)
  const a=d.assessment
  const goal=d.history[0]?.version===d.version?d.history[0].goal:null
  function select(id:number){
    if(!d.plan.includes(id))expand(true)
    choose(id)
    focusLesson()
  }
  useEffect(()=>{
    history.replaceState({...history.state,learning:{userId,version:d.version,id:selected,all}},'')
  },[userId,d.version,selected,all])
  function update(action:Action,data:Course){
    setCourse(data)
    if(action==='apply'){
      setMode(null);expand(false);choose(null);note('Đã áp dụng lộ trình mới.')
    }else if(action==='finish'){
      setMode(null);note('Đã hoàn tất đánh giá đầu vào.')
    }
  }
  return <div className="lr">
    <header className="lr-top">
      <div><h1>Lộ trình học</h1>{goal&&<small>Mục tiêu · {topic(goal)}</small>}</div>
      <div className="row">
        <UiButton variant="outline" size="default" className="btn" onClick={()=>setMode('assessment')}>
          <ClipboardList size={17}/>{a.finished?'Kết quả đánh giá':a.started?'Tiếp tục đánh giá':'Đánh giá đầu vào'}
        </UiButton>
        <UiButton variant="outline" size="default" className="btn" onClick={()=>setMode('goal')}><Target size={17}/>Mục tiêu</UiButton>
        <UiButton variant="outline" size="default" className="btn lr-reload" aria-label="Cập nhật" title="Cập nhật tiến độ" onClick={()=>{refresh();note('')}}><RefreshCw size={16}/></UiButton>
      </div>
    </header>
    {notice&&<div className="notice success row between" role="status">{notice}
      <UiButton variant="ghost" size="icon" className="icon" aria-label="Đóng thông báo" onClick={()=>note('')}><X size={16}/></UiButton>
    </div>}
    {!!plan.length&&completed===plan.length&&<div className="notice success row between">
      <strong>Bạn đã hoàn thành tất cả chủ đề trong lộ trình.</strong>
      <UiButton variant="link" size="default" className="link" onClick={()=>setMode('goal')}>Chọn mục tiêu mới <ArrowRight size={16}/></UiButton>
    </div>}
    <div className="lr-grid">
      <TopicMenu name={'Chọn chủ đề · '+completed+'/'+plan.length+' hoàn thành'}>
        <div className="lr-progress">
          <div><strong>Tiến độ lộ trình</strong><span>{completed}/{plan.length} chủ đề</span></div>
          <Progress aria-label="Tiến độ theo chủ đề" value={completed} max={plan.length||1}/>
        </div>
        <Tabs className="view-tabs" value={all?'all':'plan'} onValueChange={value=>expand(value==='all')}>
          <TabsList variant="line" className="lr-tabs" aria-label="Danh sách chủ đề">
            <TabsTrigger value="plan">Lộ trình</TabsTrigger>
            <TabsTrigger value="all">Tất cả</TabsTrigger>
          </TabsList>
          <TabsContent value={all?'all':'plan'} className="lr-list">
            {list.map((u,i)=><UiButton variant="option" size="fit" key={u.id} className="lr-choice" onClick={()=>select(u.id)}
              data-complete={u.complete} aria-pressed={u.id===current?.id}>
              <span className="lr-node">
                {u.issue?<TriangleAlert size={15}/>:u.blocked.length?<LockKeyhole size={14}/>:u.complete?<Check size={15}/>:i+1}
              </span>
              <span>{u.name}<span className="visually-hidden">
                {u.issue?'Chưa có bài học':u.blocked.length?'Chưa mở khóa':u.complete?'Hoàn thành':'Có thể học'}
              </span></span>
              <small title="Số bài đã giải trên tổng số bài">{u.solved}/{u.total}</small>
            </UiButton>)}
          </TabsContent>
        </Tabs>
      </TopicMenu>
      <div className="lr-main">
        {current?<UnitView unit={current} topic={topic} select={select} next={next} suggestion={d.suggestions.find(p=>p.topic===current.id)}/>:
          <div className="lr-panel lr-text stack"><h2>Chưa có chủ đề trong lộ trình</h2>
            <UiButton variant="outline" size="default" className="btn" onClick={()=>setMode('goal')}>Chọn mục tiêu</UiButton>
          </div>}
        {!!others.length&&<section className="lr-panel">
          <div className="lr-section-heading"><h2>Gợi ý từ chủ đề khác</h2></div>
          {others.map(p=><Exercise item={p} key={p.code} topic={topic(p.topic)}/>)}
        </section>}
      </div>
    </div>
    {mode&&<CourseDialog mode={mode} course={d} topic={topic} close={()=>setMode(null)} refresh={update}/>}
  </div>
}

export default function Learn({user,requireLogin}:PageProps){
  const {data,error,reload}=useApi<Course>(user?'learning':null)
  if(!user)return <OpenLessons login={requireLogin}/>
  if(!data||data.issue)return <Pending label="Đang tính tiến độ…" error={data?.issue||error} retry={reload}/>
  return <Workspace key={user.id} course={data} refresh={reload} userId={user.id}/>
}
