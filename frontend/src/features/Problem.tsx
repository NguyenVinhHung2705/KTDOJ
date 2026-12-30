import {Button as UiButton} from '@/components/ui/button'
import {Textarea as UiTextarea} from '@/components/ui/textarea'
import {Badge as UiBadge} from '@/components/ui/badge'
import {Input as UiInput} from '@/components/ui/input'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import {ask} from '@/components/Confirm'
import {useTheme} from 'next-themes'
import { Pending } from '../Feedback'
import { useEffect, useRef, useState } from 'react'
import { EditorSettings, SolutionEditor, useEditorPreferences } from './editor/Editor'
import { SnippetDialog, useSnippets } from './editor/Snippets'
import {
  ArrowLeft, Check, Clock, Copy, Download, FileText, Import, Play, CloudUpload, Database, Trash2, Bookmark,
  History, Moon, Sun, RefreshCw, CloudCheck, ChevronLeft, ChevronRight, Settings, Braces, Shuffle,
  List, MessagesSquare, FolderPlus, Tags, CodeXml, LogIn, ExternalLink,
} from 'lucide-react'
import ProblemContent from './ProblemContent'
import ProblemPresence from './ProblemPresence'
import { api, useApi, go, dateTime, type PageProps } from '../api/client'
import { Level } from './Catalog'
import { Verdict } from './Result'
import { TestInputs, useTestCases, invalidCase, type Sample } from './TestCases'
import { PreviewResults, usePreviews } from './PreviewResults'
import SolveLayout, { type Desk } from './SolveLayout'
import { useDraft, bytes } from './useDraft'
import { acceptedFiles, languageName, type Compiler } from './languages'

type Exam = {
  id:number; entry:number; virtual:boolean; title:string; deadline:string
  maximum:number; format:string; partial:boolean
}
type Task = {
  code:string; title:string; languages:Partial<Record<Compiler,string>>; samples:Sample[]
  difficulty:string; topic:string; seconds:number; memory:number; locked:boolean; points:number
  credit?:{url:string;name:string;external_id:string;author?:string|null;license?:string|null;tags?:string|null}|null
  statement:string; input:string; output:string; hint:string; solution:string; source:string
  lists:string[]; version:number; partial:boolean; subtasks?:Record<string,number>
  now:string; sessions:Exam[]; exam:Exam|null
}

// Countdowns tick every second. The editor only needs to update when a session ends.
function useServerClock(now:string, sessions?:Exam[]) {
  const [time,setTime]=useState(()=>Date.parse(now))
  useEffect(()=>{
    if(sessions?.length===0)return
    const offset=Date.parse(now)-Date.now()
    let timer:number
    const tick=()=>{
      window.clearTimeout(timer)
      const current=Date.now()+offset
      setTime(current)
      const next=sessions
        ? Math.min(...sessions.map(s=>Date.parse(s.deadline)-current).filter(ms=>ms>0))
        : 1000
      if(Number.isFinite(next))timer=window.setTimeout(tick,Math.min(next,2147483647))
    }
    tick()
    document.addEventListener('visibilitychange',tick)
    return ()=>{
      window.clearTimeout(timer)
      document.removeEventListener('visibilitychange',tick)
    }
  },[now,sessions])
  return time
}

function remaining(ms:number) {
  const seconds=Math.max(0,Math.ceil(ms/1000))
  return [Math.floor(seconds/3600),Math.floor(seconds/60)%60,seconds%60]
    .map(n=>String(n).padStart(2,'0')).join(':')
}

function SessionPicker({p,reload}:{p:Task;reload:()=>void}) {
  const time=useServerClock(p.now)
  const sessions=p.sessions.filter(s=>Date.parse(s.deadline)>time)
  const single=sessions.length===1
  return <section className="card stack sd-sessions">
    <a className="link" href="#/problems"><ArrowLeft size={16}/> Kho bài tập</a>
    <h1>{p.title}</h1>
    {!sessions.length ? <>
      <p>Cuộc thi đã kết thúc.</p>
      <UiButton variant="default" size="default" className="btn primary" onClick={reload}>Luyện tập</UiButton>
    </> : <>
      <p>{single ? 'Bạn đang làm bài này trong một cuộc thi.' : 'Bài này có trong nhiều cuộc thi bạn đang tham gia. Hãy chọn nơi nộp bài.'}</p>
      {sessions.map(s=><div className="sd-session" key={s.entry}>
        <div className="sd-session-info">
          <h2>{s.title}</h2>
          <small>#{s.id} · {s.virtual?'Thi ảo · ':''}{s.format} · {s.maximum} điểm</small>
          <span><Clock size={15}/> Còn {remaining(Date.parse(s.deadline)-time)}</span>
        </div>
        <UiButton asChild variant="default"><a className="btn primary" href={'#/problem/'+encodeURIComponent(p.code)+'/'+s.entry}
          aria-label={single?'Tiếp tục thi':'Chọn '+s.title+' #'+s.id}>{single?'Tiếp tục thi':'Chọn cuộc thi'}</a></UiButton>
      </div>)}
      <small>Mỗi phiên thi có bản nháp và lịch sử nộp bài riêng.</small>
    </>}
  </section>
}

function ExamClock({exam,now}:{exam:Exam;now:string}) {
  const time=useServerClock(now)
  const left=Date.parse(exam.deadline)-time
  return <small className="sd-countdown" title={'Hạn nộp '+dateTime(exam.deadline)}>Còn {remaining(left)}</small>
}

function CopyText({value,label}:{value:string;label:string}) {
  const [state,set]=useState('')
  const [dismissed,dismiss]=useState(false)
  const timer=useRef<number | undefined>(undefined)
  useEffect(()=>()=>window.clearTimeout(timer.current),[])
  async function copy(){
    try {
      await navigator.clipboard.writeText(value)
      set('Đã sao chép')
    } catch {
      window.prompt('Hãy sao chép nội dung bên dưới',value)
      return
    }
    window.clearTimeout(timer.current)
    timer.current=window.setTimeout(()=>set(''),1500)
  }
  return <UiButton variant="ghost" size="icon" className="icon copy-action" aria-label={label} onClick={copy}
    onFocus={()=>dismiss(false)} onPointerEnter={()=>dismiss(false)}
    onKeyDown={e=>{if(e.key==='Escape')dismiss(true)}}>
    {state?<Check size={16}/>:<Copy size={16}/>}
    <span className="copy-feedback" data-visible={!!state} role="status">{state}</span>
    {!state&&!dismissed&&<span className="copy-hint" aria-hidden="true">Sao chép</span>}
  </UiButton>
}
function Discussion({path,user,requireLogin}:{path:string}&PageProps){
  const {data,error,reload}=useApi(path)
  const [text,set]=useState(''), [err,msg]=useState('')
  const send=async (remove?:number)=>{
    if(!user)return requireLogin()
    if(remove&&!await ask('Xóa thảo luận này? Nội dung đã xóa sẽ không thể khôi phục.'))return
    try {msg(''); await api(path,remove?{remove}:{text}); if(!remove)set(''); reload()}catch(e){msg((e as Error).message)}
  }
  return <div className="stack"><UiTextarea rows={3} aria-label="Nội dung thảo luận" placeholder="Viết thảo luận về bài tập…" maxLength={1500} value={text} onChange={e=>set(e.target.value)}/>
    <UiButton variant="outline" size="default" className="btn" onClick={()=>send()}>Gửi thảo luận</UiButton>
    {(error||!data)&&<Pending error={error} retry={reload} label="Đang tải thảo luận…"/>}
    {err&&<div className="error" role="alert">{err}</div>}
    {data?.items.map((c:any)=><article className="bubble" key={c.id}><div className="row">
      <a href={'#/profile/'+c.author} className="link">{c.author}</a><small>{dateTime(c.created)}</small>
      {(user?.username===c.author||user?.admin||user?.permissions.includes('discussions.change_comment'))&&<UiButton variant="ghost" size="icon" className="icon" title="Xóa" aria-label={'Xóa thảo luận của '+c.author} onClick={()=>send(c.id)}><Trash2 size={16}/></UiButton>}</div>
      <div className="prose">{c.text}</div></article>)}
    {data&&!data.items.length&&<p className="muted">Chưa có thảo luận.</p>}</div>
}

function ProblemSource({credit,source}:Pick<Task,'credit'|'source'>){
  if(!credit&&(!source||source.startsWith('KTDOJ · Bài tự biên soạn')))return null
  return <div className="sd-source">
    <span>Nguồn</span>
    {credit?<a href={credit.url} target="_blank" rel="noopener noreferrer" title="Mở đề gốc trong thẻ mới">
      {credit.name||'Đề gốc'}{credit.external_id&&' · '+credit.external_id} <ExternalLink size={13} aria-hidden="true"/>
    </a>:<span>{source}</span>}
    {credit?.author&&<span>Tác giả · {credit.author}</span>}
  </div>
}

function Statement({p,path,user,requireLogin,ended,discuss,write}:{p:Task;path:string;ended:boolean;discuss:()=>void;write:()=>void}&PageProps){
  const [label,setLabel]=useState('Đã lưu'), [err,msg]=useState('')
  const [lists,setLists]=useState(p.lists)
  const [saving,setSaving]=useState(false)
  const [organizing,organize]=useState(false)
  const saved=lists.includes('Đã lưu')
  const save=async (name:string,saved:boolean)=>{
    if(!user)return requireLogin()
    if(saving)return
    setSaving(true)
    try{
      name=name.trim()
      await api(path+'/bookmark',{label:name,saved})
      setLists(old=>saved?Array.from(new Set([...old,name])):old.filter(x=>x!==name))
      msg('')
    }catch(e){msg((e as Error).message)}finally{setSaving(false)}
  }
  return <>
    <div className="stack sd-reading">
    <h1>{p.title}</h1>
    <ProblemSource credit={p.credit} source={p.source}/>
    <div className="row muted sd-meta"><Level level={p.difficulty}/>
      <span><Tags size={14}/>{p.topic}</span>
      <b>{p.exam?p.exam.maximum+' điểm '+p.exam.format:p.points+' điểm'}</b>
      <span><Clock size={14}/> {p.seconds} s</span><span><Database size={14}/> {p.memory} MiB</span></div>
    {p.locked&&<div className="notice">Gợi ý, lời giải và thảo luận tạm đóng khi thi.</div>}
    <ProblemContent statement={p.statement} input={p.input} output={p.output}
      compact={p.credit?.url.startsWith('https://oj.vnoi.info/')||p.code.startsWith('vnoj-')}>
    {p.subtasks&&Object.keys(p.subtasks).length>0&&(p.exam?.partial??p.partial)&&<div className="bubble stack">
      <b>Điểm theo subtask</b>
      <div className="row">{Object.entries(p.subtasks).map(([name,points])=>
        <UiBadge variant="secondary" className="badge" key={name}>{name} · {+(points*(p.exam?.maximum??p.points)/p.points).toFixed(3)} điểm</UiBadge>)}</div>
      <small>Đúng tất cả test trong nhóm để nhận điểm nhóm đó. Ví dụ không tính điểm.</small>
    </div>}
    {p.samples.map((s:Sample,i:number)=><div key={i} className="split samples">
      {(['input','output'] as const).map(k=><div className="bubble" key={k}><div className="row between"><b>{k==='input'?'Input':'Output'} {i+1}</b><CopyText value={s[k]} label={'Sao chép '+(k==='input'?'Input ':'Output ')+(i+1)}/></div><pre>{s[k]}</pre></div>)}
    </div>)}
    </ProblemContent>
    {p.credit?.license&&<small>Giấy phép · {p.credit.license}</small>}
    <small>{p.credit?.tags&&p.credit.tags+' · '}{(p.exam?.partial??p.partial)?'Tính điểm thành phần':'Cần đúng toàn bộ'}</small>
    </div>
    {organizing&&<div className="sd-collections">
      <div className="row"><UiInput className="grow" aria-label="Tên danh sách" value={label} onChange={e=>setLabel(e.target.value)} maxLength={60}/>
      <UiButton variant="outline" size="default" className="btn" disabled={saving||!label.trim()} onClick={()=>save(label,true)}>Lưu vào danh sách</UiButton></div>
      <div className="row">{lists.map((name:string)=><UiButton variant="ghost" size="fit" className="badge" title="Bỏ lưu" key={name} onClick={()=>save(name,false)}>{name} ×</UiButton>)}</div>
    </div>}
    {err&&<div className="error">{err}</div>}
    <div className="sd-foot">
      {!ended&&<UiButton variant="default" size="default" className="btn primary sd-write" title={user?'Mở trình soạn thảo':'Đăng nhập để viết mã'} onClick={write}><CodeXml size={15}/>Viết mã</UiButton>}
      <UiButton variant="ghost" size="icon" className="icon" disabled={saving} aria-pressed={saved} aria-label={saved?'Bỏ lưu bài':'Lưu bài'}
        title={saved?'Bỏ lưu bài':'Lưu bài'} onClick={()=>save('Đã lưu',!saved)}><Bookmark size={16} fill={saved?'currentColor':'none'}/></UiButton>
      <UiButton variant="ghost" size="icon" className="icon" aria-expanded={organizing} aria-label="Quản lý danh sách" title="Quản lý danh sách"
        onClick={()=>user?organize(!organizing):requireLogin()}><FolderPlus size={16}/></UiButton>
      {!p.locked&&<UiButton variant="ghost" size="icon" className="icon" title="Thảo luận" aria-label="Mở thảo luận" onClick={discuss}><MessagesSquare size={16}/></UiButton>}
      <a className="icon" aria-label="Xem PDF" title="Xem PDF" href={'/api/'+path+'/pdf/'} target="_blank" rel="noreferrer"><FileText size={16}/></a>
      <a className="icon" aria-label="Tải đề" title="Tải đề" href={'/api/'+path+'/pdf/?download=1'}><Download size={16}/></a>
      <ProblemPresence path={path} userId={user?.id} entry={p.exam?.entry} ended={ended}/>
    </div>
  </>
}

function Submissions({code,mine,entry}:{code:string;mine:boolean;entry:string|null}){
  const scope=entry||'practice'
  const {data,error,reload}=useApi('submissions?problem='+encodeURIComponent(code)+'&mine='+(mine?'1&entry='+scope:'0'))
  return <div className="stack">
    <div className="row between"><b>{mine?(entry?'Bài nộp trong phiên thi này':'Bài nộp luyện tập'):'Bài nộp công khai'}</b>
      <UiButton variant="ghost" size="icon" className="icon" aria-label="Cập nhật bài nộp" onClick={reload}><RefreshCw size={16}/></UiButton></div>
    {error||!data?<Pending error={error} retry={reload} label="Đang tải bài nộp…"/>:
      data.items.length===0?<p>Chưa có bài nộp.</p>:data.items.map((s:any)=>
        <a className="row between bubble" href={'#/submission/'+s.id} key={s.id}>
          <span>#{s.id} · {languageName(s.language)}{s.entry?' · Thi':''}</span>
          <small>{dateTime(s.created)}</small><Verdict item={s}/>
        </a>)}
    <a href={'#/submissions/'+code+(mine?'/'+scope:'')} className="link"><History size={16}/>Xem lịch sử nộp bài</a>
  </div>
}

export default function Problem(props:PageProps) {
  const {parts}=props
  const path='problems/'+encodeURIComponent(parts[1])
  const {data,error,reload}=useApi<Task>(path+(parts[2]?'?entry='+encodeURIComponent(parts[2]):''))
  if(!data)return <Pending error={error} retry={reload} label="Đang tải đề bài…">
    {parts[2]&&<UiButton asChild variant="outline"><a className="btn" href={'#/problem/'+encodeURIComponent(parts[1])}>Mở từ kho bài tập</a></UiButton>}
  </Pending>
  if(!parts[2]&&data.locked)return <SessionPicker p={data} reload={reload}/>
  return <Workspace {...props} p={data} path={path}/>
}

function PracticeNavigation({code}:{code:string}){
  const [loading,setLoading]=useState(false)
  const [error,setError]=useState('')
  const live=useRef(true)
  useEffect(()=>{live.current=true;return ()=>{live.current=false}},[])
  async function jump(direction:number){
    setLoading(true);setError('')
    try{
      const {items}=await api<{items:{code:string;ac:number}[]}>('problems')
      if(!live.current)return
      items.sort((a,b)=>b.ac-a.ac||a.code.localeCompare(b.code,'vi',{numeric:true}))
      const index=items.findIndex(p=>p.code===code)
      if(items.length<2||index<0){setError('Chưa có bài khác.');return}
      const step=direction||1+Math.floor(Math.random()*(items.length-1))
      go('problem/'+encodeURIComponent(items[(items.length+index+step)%items.length].code))
    }catch(e){if(live.current)setError((e as Error).message)}
    finally{if(live.current)setLoading(false)}
  }
  return <>
    <a href="#/problems" className="sd-back" title="Kho bài tập" aria-label="Kho bài tập"><List size={18}/><span>Kho bài tập</span></a>
    <div className="sd-jump">
      <UiButton variant="ghost" size="icon" className="icon" title="Bài trước" aria-label="Bài trước" disabled={loading} onClick={()=>jump(-1)}><ChevronLeft size={17}/></UiButton>
      <UiButton variant="ghost" size="icon" className="icon" title="Bài tiếp theo" aria-label="Bài tiếp theo" disabled={loading} onClick={()=>jump(1)}><ChevronRight size={17}/></UiButton>
      <UiButton variant="ghost" size="icon" className="icon" title="Bài ngẫu nhiên" aria-label="Bài ngẫu nhiên" disabled={loading} onClick={()=>jump(0)}><Shuffle size={16}/></UiButton>
    </div>
    {error&&<UiButton variant="ghost" size="fit" className="sd-jump-error" onClick={()=>setError('')}>{error} ×</UiButton>}
  </>
}

function Workspace(props:PageProps & {p:Task;path:string}){
  const {p,path,user,requireLogin,parts}=props
  const entry=p.exam?String(p.exam.entry):null
  const time=useServerClock(p.now,p.sessions)
  const ended=!!p.exam&&Date.parse(p.exam.deadline)<=time
  const otherSessions=p.sessions.some(s=>s.entry!==p.exam?.entry&&Date.parse(s.deadline)>time)
  const problemUrl='#/problem/'+encodeURIComponent(p.code)
  const scope='ktdoj:'+(user?.id??'guest')+':'+p.code+':'+(entry||'practice')
  const desk=useRef<Desk>(null)
  function loginToWrite(){
    const destination=parts.map(encodeURIComponent).join('/')+'?editor=1'
    go('login/'+encodeURIComponent(destination))
  }
  function write(){
    desk.current?.open('code')
    requestAnimationFrame(()=>document.querySelector<HTMLElement>('.sd-code .cm-content')?.focus({preventScroll:true}))
  }
  useEffect(()=>{
    if(!user||entry||p.locked)return
    try{localStorage.setItem('ktdoj:'+user.id+':last-practice',p.code)}catch{ /* Storage is optional. */ }
  },[user?.id,entry,p.locked,p.code])
  useEffect(()=>{
    const query=new URLSearchParams(location.hash.split('?')[1])
    if(query.get('editor')==='1')write()
    else if(!p.locked&&query.get('discussion')==='1')desk.current?.open('discussion')
  },[p.locked])
  const [settings,openSettings]=useState(false)
  const [snippetDialog,openSnippets]=useState(false)
  const snippets=useSnippets(user?.id??0)
  const prefs=useEditorPreferences(user?.id??0)
  const draft=useDraft(scope,p.languages,prefs.all)
  const {source,filename,language,compiler}=draft
  const {resolvedTheme}=useTheme()
  const [override,setDark]=useState<boolean>()
  const dark=override??resolvedTheme==='dark'
  const tests=useTestCases(scope,p.samples,!!user)
  const preview=usePreviews()
  const [busy,lock]=useState(false)
  const [err,msg]=useState('')
  const pending=useRef(false)
  const live=useRef(true)
  const last=useRef({token:'',payload:''})
  const file=useRef<HTMLInputElement>(null)
  useEffect(()=>{live.current=true; return ()=>{live.current=false}},[])
  const invalid=!p.languages[compiler]?'Chưa có ngôn ngữ khả dụng.':
    bytes(source)>65536?'Mã nguồn vượt 64 KiB.':source.includes('\0')?'Mã nguồn có ký tự không hợp lệ.':
    !source.trim()?'Hãy nhập mã nguồn.':''
  const badInput=invalidCase(tests.active)
  const blocked=busy||draft.loading||ended||(!entry&&(p.locked||!!parts[2]))
  const program={problem:p.code,entry,expected_user:user?.id??0,source,filename,language:compiler}
  function run(all=false){
    if(!user)return loginToWrite()
    if(blocked||pending.current||preview.running||invalid)return
    const cases=all?tests.cases:[tests.active]
    const bad=cases.find(invalidCase)
    if(bad){
      tests.choose(tests.cases.indexOf(bad))
      desk.current?.open('input')
      return
    }
    msg('')
    desk.current?.open('result')
    void preview.play(program,cases,all?tests.selection:0)
  }
  async function submit(){
    if(!user)return loginToWrite()
    if(blocked||pending.current||invalid)return
    const body={...program,preview:false,stdin:''}
    const payload=JSON.stringify(body)
    pending.current=true
    lock(true);msg('')
    try {
      if(last.current.payload!==payload)last.current={payload,token:crypto.randomUUID()}
      const {id}=await api('submit',{...body,token:last.current.token},AbortSignal.timeout?.(25000))
      if(!Number.isSafeInteger(id)||id<=0)throw Error('Chưa nhận được mã bài. Hãy kiểm tra lịch sử trước khi gửi lại.')
      last.current={payload:'',token:''}
      if(live.current)go('submission/'+id)
    } catch(e){
      msg(e instanceof TypeError || (e as Error).name==='TimeoutError'
        ?'Chưa nhận được phản hồi. Kiểm tra lịch sử hoặc thử lại với cùng nội dung.':(e as Error).message)
    } finally {pending.current=false;lock(false)}
  }
  const title=<>
    {p.exam?<a href={'#/contests/'+p.exam.id+(p.exam.virtual?'/virtual':'')}
      className="sd-back" title={p.exam.title} aria-label={p.exam.title}><ArrowLeft size={16}/><span>{p.exam.title}</span></a>:
      <PracticeNavigation code={p.code}/>}
    <strong title={p.title}>{p.code}</strong>
    {p.exam&&!ended&&<ExamClock exam={p.exam} now={p.now}/>}
    {ended&&<small>Đã hết giờ</small>}
  </>
  const actions=<>
    <UiButton variant="outline" size="default" className="btn" disabled={blocked||!!invalid||badInput||preview.running} onClick={()=>run()} title={'Chạy '+tests.active.name+' · Không tính điểm'}>
      <Play size={15}/>{preview.running?'Đang chạy…':'Chạy thử'}</UiButton>
    <UiButton variant="default" size="default" className="btn primary" title={'Chấm điểm bằng bộ test chính thức · '+p.code+' · '+compiler} disabled={blocked||!!invalid} onClick={submit}>
      <CloudUpload size={17}/>{busy?'Đang nộp…':entry?'Nộp bài thi':'Nộp bài'}</UiButton>
  </>
  const issue = err||invalid||(badInput?tests.active.name+' có ô vượt 16 KiB hoặc chứa ký tự không hợp lệ.':'')
  const status=<>
    {p.exam&&<div className={'sd-session-bar'+(ended?' ended':'')}>
      <span>{ended?'Cuộc thi đã kết thúc':p.exam.virtual?'Thi ảo':'Đang thi'} · <b>{p.exam.title}</b> #{p.exam.id}</span>
      {ended ? <UiButton asChild variant="outline"><a className="btn" href={problemUrl}>
        {otherSessions?'Chọn phiên đang thi':'Luyện tập'}
      </a></UiButton> : otherSessions&&<a className="link" href={problemUrl}>Đổi cuộc thi</a>}
    </div>}
    {issue&&<div className="sd-alert" role="alert">{issue}
      {err&&<UiButton variant="link" size="default" className="link" onClick={()=>msg('')}>Đóng</UiButton>}
      {!err&&<UiButton variant="link" size="default" className="link" onClick={()=>desk.current?.open(invalid?'code':'input')}>Sửa</UiButton>}
    </div>}
    {draft.warning&&<div className="sd-alert" role="alert">{draft.warning}
      <UiButton variant="link" size="default" className="link" onClick={draft.save}>Lưu bản này</UiButton></div>}
  </>
  const code=<div className="editor">
    <div className="sd-editor-tools">
      <UiNativeSelect inline aria-label="Ngôn ngữ" value={compiler} title={p.languages[compiler]} disabled={!draft.options.length||draft.loading}
        onChange={e=>draft.change(e.target.value as Compiler)}>
        {!draft.options.length&&<option value={compiler}>Tạm ngừng</option>}
        {draft.options.map(k=><option value={k} key={k}>{p.languages[k]}</option>)}
      </UiNativeSelect>
      <div className="row">
        {user&&<>
          <UiButton variant="link" size="default" className="link sn-button" title="Snippet của tôi" onClick={()=>{
            openSnippets(true)
          }}>
            <Braces size={15}/>Snippet</UiButton>
          <UiButton variant="link" size="default" className="link" disabled={draft.loading} onClick={()=>file.current?.click()}><Import size={15}/>Mở tệp</UiButton>
          <UiInput ref={file} hidden type="file" accept={acceptedFiles} onChange={e=>{
            const picked=e.target.files?.[0];if(picked)draft.upload(picked);e.target.value=''
          }}/>
        </>}
        <CopyText value={source} label="Sao chép mã nguồn"/>
        {user&&<UiButton variant="ghost" size="icon" className="icon" aria-label="Cài đặt trình soạn thảo" title="Cài đặt trình soạn thảo"
          onClick={()=>openSettings(true)}><Settings size={16}/></UiButton>}
        <UiButton variant="ghost" size="icon" className="icon" aria-label={dark?'Nền sáng':'Nền tối'} title={dark?'Nền sáng':'Nền tối'} onClick={()=>setDark(!dark)}>
          {dark?<Sun size={16}/>:<Moon size={16}/>}</UiButton>
      </div>
    </div>
    {!user&&<UiButton variant="link" size="fit" className="sd-login link" onClick={loginToWrite}><LogIn size={15}/>Đăng nhập để viết và chạy mã <ChevronRight size={15}/></UiButton>}
    {draft.error&&<div role="alert" className="sd-alert">{draft.error}</div>}
    {user&&settings&&<EditorSettings close={()=>openSettings(false)} language={language} prefs={prefs}/>}
    {user&&snippetDialog&&<SnippetDialog close={()=>openSnippets(false)} language={language} snippets={snippets}
      spaces={prefs.all[language].spaces} suggest={prefs.all[language].suggest}/>}
    <SolutionEditor key={language} language={language} prefs={prefs.all[language]} dark={dark} readOnly={!user||draft.loading}
      value={source} update={draft.update} snippets={snippets.all[language]}/>
    {user&&<div className="sd-caption">
      <span>{!draft.warning&&<CloudCheck size={14}/>} {filename||(draft.warning?'Chưa lưu':'Bản nháp trên trình duyệt')}</span>
      <UiButton variant="ghost" size="fit" className="sd-spaces" title="Chỉnh số dấu cách" onClick={()=>openSettings(true)}>
        Spaces: {prefs.all[language].spaces}
      </UiButton>
      <span>{bytes(source)} B</span>
    </div>}
  </div>
  const input=<TestInputs tests={tests} runAll={()=>run(true)} blocked={blocked||!!invalid||preview.running}/>
  const result=<PreviewResults preview={preview} choose={tests.choose} cases={tests.cases} current={tests.active} language={compiler} source={source}
    edit={write} run={()=>run()} disabled={blocked||!!invalid||badInput} submitLabel={entry?'Nộp bài thi':'Nộp bài'}/>
  const resource=(text:string)=>user?<div className="prose">{text||'Chưa công bố.'}</div>:
    <UiButton variant="link" size="default" className="link" onClick={requireLogin}>Đăng nhập để xem nội dung</UiButton>
  return <SolveLayout ref={desk} storageKey={'ktdoj:desk:v1:'+(user?.id??'guest')+':'+(p.locked?'locked':'open')}
    title={title} actions={actions} status={status} clockScope={scope} panels={{
      statement:<Statement {...props} ended={ended} write={user?write:loginToWrite} discuss={()=>desk.current?.open('discussion')}/>,code,input,result,
      history:<Submissions code={p.code} mine={!!user} entry={entry}/>,
      ...(!p.locked?{hint:resource(p.hint),solution:resource(p.solution),discussion:<Discussion {...props} path={path+'/comments'}/>}:{})
    }}/>
}
