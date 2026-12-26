import { useEffect, useRef, useState } from 'react'
import CodeMirror from '@uiw/react-codemirror'
import { cpp } from '@codemirror/lang-cpp'
import { python } from '@codemirror/lang-python'
import { oneDark } from '@codemirror/theme-one-dark'
import {
  ArrowLeft, Check, Clock, Copy, Download, FileText, Import, Play, Send, Database, Trash2, Bookmark,
  History, Moon, Sun, RefreshCw, CloudCheck, ChevronRight,
} from 'lucide-react'
import MathText from './MathText'
import { api, useApi, go, dateTime, type PageProps } from '../api/client'
import { Level } from './Catalog'
import { Verdict } from './Result'
import { TestInputs, useTestCases, invalidCase, type Sample } from './TestCases'
import { PreviewResults, usePreviews } from './PreviewResults'
import SolveLayout, { type Desk } from './SolveLayout'
import { useDraft, bytes, type Language } from './useDraft'

const extensions={CPP17:[cpp()], PY3:[python()]}
type Task = {
  code:string; title:string; languages:Partial<Record<Language,string>>; samples:Sample[]
  difficulty:string; topic:string; seconds:number; memory:number; locked:boolean; points:number
  credit?:{url:string;author:string;license:string;tags:string;algorithm:string}; statement:string; input:string; output:string; hint:string; solution:string; source:string
  lists:string[]; version:number; partial:boolean
  exam?:{id:number; virtual:boolean; title:string; deadline:string; maximum:number; format:string; partial:boolean}
}

function CopyText({value}:{value:string}) {
  const [state,set]=useState('')
  return <button className="icon" title={state||'Sao chép'} aria-label={state||'Sao chép'} onClick={async()=>{
    try{await navigator.clipboard.writeText(value);set('Đã sao chép')}
    catch{set('Hãy sao chép thủ công');window.prompt('Hãy sao chép nội dung bên dưới',value)}
    setTimeout(()=>set(''),1500)
  }}>{state==='Đã sao chép'?<Check size={16}/>:<Copy size={16}/>}</button>
}
function Discussion({path,user,requireLogin}:{path:string}&PageProps){
  const {data,error,reload}=useApi(path)
  const [text,set]=useState(''), [err,msg]=useState('')
  const send=async (remove?:number)=>{
    if(!user)return requireLogin()
    try {msg(''); await api(path,remove?{remove}:{text}); if(!remove)set(''); reload()}catch(e){msg((e as Error).message)}
  }
  return <div className="stack"><textarea rows={3} placeholder="Viết thảo luận về bài tập…" maxLength={1500} value={text} onChange={e=>set(e.target.value)}/>
    <button className="btn" onClick={()=>send()}>Gửi thảo luận</button>
    {(error||err)&&<div className="error">{error||err}</div>}
    {data?.items.map((c:any)=><article className="bubble" key={c.id}><div className="row">
      <a href={'#/profile/'+c.author} className="link">{c.author}</a><small>{dateTime(c.created)}</small>
      {(user?.username===c.author||user?.admin||user?.permissions.includes('discussions.change_comment'))&&<button className="icon" title="Xóa" onClick={()=>send(c.id)}><Trash2 size={16}/></button>}</div>
      <div className="prose">{c.text}</div></article>)}
    {data&&!data.items.length&&<p className="muted">Chưa có thảo luận.</p>}</div>
}

function Statement({p,path,user,requireLogin}:{p:Task;path:string}&PageProps){
  const [label,setLabel]=useState('Đã lưu'), [err,msg]=useState('')
  const [lists,setLists]=useState(p.lists)
  const [saving,setSaving]=useState(false)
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
  return <div className="stack sd-reading">
    <div className="row between"><h1>{p.title}</h1><Level level={p.difficulty}/></div>
    <div className="row muted sd-meta"><b>{p.exam?p.exam.maximum+' điểm '+p.exam.format:p.points+' điểm'}</b>
      <span>{p.topic}</span><span><Clock size={14}/> {p.seconds} s</span><span><Database size={14}/> {p.memory} MiB</span></div>
    {p.locked&&<div className="notice">Gợi ý, lời giải và thảo luận tạm đóng khi thi.{!p.exam&&' Hãy mở bài từ cuộc thi để nộp.'}</div>}
    <div className="prose"><MathText text={p.statement}/></div>
    <h3>Dữ liệu vào</h3><div className="prose"><MathText text={p.input}/></div>
    <h3>Dữ liệu ra</h3><div className="prose"><MathText text={p.output}/></div>
    {p.samples.map((s:Sample,i:number)=><div key={i} className="split samples">
      {(['input','output'] as const).map(k=><div className="bubble" key={k}><div className="row between"><b>{k==='input'?'Input':'Output'} {i+1}</b><CopyText value={s[k]}/></div><pre>{s[k]}</pre></div>)}
    </div>)}
    <small>{p.credit && <><a href={p.credit.url} target="_blank" rel="noreferrer">Đề gốc</a> · {[p.credit.author,p.credit.license,p.credit.tags].filter(Boolean).map(x=>x+' · ')}</>}{!p.credit&&p.source&&!p.source.startsWith('KTDOJ · Bài tự biên soạn')&&p.source+' · '}{(p.exam?.partial??p.partial)?'Tính điểm thành phần':'Cần đúng toàn bộ'}</small>
    <div className="row"><a className="btn" href={'/api/'+path+'/pdf/'} target="_blank" rel="noreferrer"><FileText size={15}/>Xem PDF</a>
      <a className="btn" href={'/api/'+path+'/pdf/?download=1'}><Download size={15}/>Tải đề</a>
    </div>
    <div className="row"><input className="grow" aria-label="Tên danh sách" value={label} onChange={e=>setLabel(e.target.value)} maxLength={60}/>
    <button className="btn" disabled={saving} onClick={()=>save(label,true)}><Bookmark size={15}/>Lưu vào danh sách</button></div>
    <div className="row">{lists.map((name:string)=><button className="badge" title="Bỏ lưu" key={name} onClick={()=>save(name,false)}>{name} ×</button>)}</div>
    {err&&<div className="error">{err}</div>}
  </div>
}

function Submissions({code,mine}:{code:string;mine:boolean}){
  const {data,error,reload}=useApi('submissions?problem='+encodeURIComponent(code)+'&mine='+(mine?'1':'0'))
  return <div className="stack">
    <div className="row between"><b>{mine?'Bài đã nộp của tôi':'Bài nộp công khai'}</b>
      <button className="icon" aria-label="Cập nhật bài nộp" onClick={reload}><RefreshCw size={16}/></button></div>
    {error?<p className="error">{error}</p>:!data?<small>Đang tải…</small>:
      data.items.length===0?<p>Chưa có bài nộp.</p>:data.items.map((s:any)=>
        <a className="row between bubble" href={'#/submission/'+s.id} key={s.id}>
          <span>#{s.id} · {s.language}{s.entry?' · Thi':''}</span>
          <small>{dateTime(s.created)}</small><Verdict item={s}/>
        </a>)}
    <a href={'#/submissions/'+code} className="link"><History size={16}/>Bài nộp của đề này</a>
  </div>
}

export default function Problem(props:PageProps) {
  const {parts}=props
  const path='problems/'+encodeURIComponent(parts[1])
  const {data,error,reload}=useApi<Task>(path+(parts[2]?'?entry='+encodeURIComponent(parts[2]):''))
  if(!data)return <div className={error?'error':'empty'}>{error||'Đang tải đề bài…'}
    {error&&<button className="link" onClick={reload}>Thử lại</button>}</div>
  return <Workspace {...props} p={data} path={path}/>
}

function Workspace(props:PageProps & {p:Task;path:string}){
  const {p,path,user,requireLogin,parts}=props
  const entry=parts[2]||null
  const scope='ktdoj:'+(user?.id??'guest')+':'+p.code+':'+(entry||'practice')
  const desk=useRef<Desk>(null)
  const draft=useDraft(scope,p.languages)
  const {source,filename,language}=draft
  const [dark,setDark]=useState(false)
  const tests=useTestCases(scope,p.samples,!!user)
  const preview=usePreviews()
  const [busy,lock]=useState(false)
  const [err,msg]=useState('')
  const pending=useRef(false)
  const live=useRef(true)
  const last=useRef({token:'',payload:''})
  const file=useRef<HTMLInputElement>(null)
  useEffect(()=>{live.current=true; return ()=>{live.current=false}},[])
  const invalid=!p.languages[language]?'Chưa có ngôn ngữ khả dụng.':
    bytes(source)>65536?'Mã nguồn vượt 64 KiB.':source.includes('\0')?'Mã nguồn có ký tự không hợp lệ.':
    !source.trim()?'Hãy nhập mã nguồn.':''
  const badInput=invalidCase(tests.active)
  const blocked=busy||draft.loading||(!entry&&p.locked)
  const program={problem:p.code,entry,expected_user:user?.id??0,source,filename,language}
  function run(all=false){
    if(!user)return requireLogin()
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
    if(!user)return requireLogin()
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
    <a href={p.exam?'#/contests/'+p.exam.id+(p.exam.virtual?'/virtual':''):'#/problems'}
      className="sd-back" title={p.exam?.title||'Kho bài tập'}><ArrowLeft size={16}/>{p.exam?.title||'Kho bài tập'}</a>
    <ChevronRight size={14}/><strong title={p.title}>{p.code}</strong>
    {p.exam&&<small>Hạn nộp {dateTime(p.exam.deadline)}</small>}
  </>
  const actions=<>
    <button className="btn" disabled={blocked||!!invalid||badInput||preview.running} onClick={()=>run()} title={'Chạy '+tests.active.name}>
      <Play size={15}/>{preview.running?'Đang chạy…':'Chạy thử'}</button>
    <button className="btn primary" title={p.code+' · '+language} disabled={blocked||!!invalid} onClick={submit}>
      <Send size={15}/>{busy?'Đang nộp…':entry?'Nộp bài thi':'Nộp bài'}</button>
  </>
  const issue = err||invalid||(badInput?tests.active.name+' có ô vượt 16 KiB hoặc chứa ký tự không hợp lệ.':'')
  const status=<>
    {issue&&<div className="sd-alert" role="alert">{issue}
      {err&&<button className="link" onClick={()=>msg('')}>Đóng</button>}
      {!err&&<button className="link" onClick={()=>desk.current?.open(invalid?'code':'input')}>Sửa</button>}
    </div>}
    {draft.warning&&<div className="sd-alert" role="alert">{draft.warning}
      <button className="link" onClick={draft.save}>Lưu bản này</button></div>}
  </>
  const code=<div className="editor">
    <div className="sd-editor-tools">
      <select aria-label="Ngôn ngữ" value={language} disabled={!draft.options.length||draft.loading}
        onChange={e=>draft.change(e.target.value as Language)}>
        {!draft.options.length&&<option value={language}>Tạm ngừng</option>}
        {draft.options.map(k=><option value={k} key={k}>{p.languages[k]}</option>)}
      </select>
      <div className="row">
        {user&&<>
          <button className="link" disabled={draft.loading} onClick={()=>file.current?.click()}><Import size={15}/>Mở tệp</button>
          <input ref={file} hidden type="file" accept=".cpp,.py" onChange={e=>{
            const picked=e.target.files?.[0];if(picked)draft.upload(picked);e.target.value=''
          }}/>
        </>}
        <CopyText value={source}/>
        <button className="icon" aria-label={dark?'Nền sáng':'Nền tối'} title={dark?'Nền sáng':'Nền tối'} onClick={()=>setDark(!dark)}>
          {dark?<Sun size={16}/>:<Moon size={16}/>}</button>
      </div>
    </div>
    {!user&&<button className="sd-login link" onClick={requireLogin}>Đăng nhập để viết và chạy mã</button>}
    {draft.error&&<div role="alert" className="sd-alert">{draft.error}</div>}
    <CodeMirror className="sd-mirror" readOnly={!user||draft.loading} key={language} value={source} onChange={v=>draft.update(v)}
      height="100%" theme={dark?oneDark:'light'} extensions={extensions[language]} aria-label="Mã nguồn"/>
    {user&&<div className="sd-caption">
      <span>{!draft.warning&&<CloudCheck size={14}/>} {filename||(draft.warning?'Chưa lưu':'Bản nháp trên trình duyệt')}</span>
      <span>{bytes(source)} B</span>
    </div>}
  </div>
  const input=<TestInputs tests={tests} runAll={()=>run(true)} blocked={blocked||!!invalid||preview.running}/>
  const result=<PreviewResults preview={preview} choose={tests.choose} cases={tests.cases} current={tests.active} language={language} source={source}/>
  const resource=(text:string)=>user?<div className="prose">{text||'Chưa công bố.'}</div>:
    <button className="link" onClick={requireLogin}>Đăng nhập để xem nội dung</button>
  return <SolveLayout ref={desk} storageKey={'ktdoj:desk:v1:'+(user?.id??'guest')+':'+(p.locked?'locked':'open')}
    title={title} actions={actions} status={status} panels={{
      statement:<Statement {...props}/>,code,input,result,
      history:<Submissions code={p.code} mine={!!user}/>,
      ...(!p.locked?{hint:resource(p.hint),solution:resource(p.solution),discussion:<Discussion {...props} path={path+'/comments'}/>}:{})
    }}/>
}
