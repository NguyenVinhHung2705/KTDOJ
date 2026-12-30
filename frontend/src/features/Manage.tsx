import {Modal} from '@/components/Modal'
import { AdminWorkspace } from './admin/Workspace'
import {Button as UiButton} from '@/components/ui/button'
import {Input as UiInput} from '@/components/ui/input'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import { Pending, SignInPrompt } from '../Feedback'
import { lazy, useEffect, useRef, useState, type FormEvent } from 'react'
import {
  Activity, ArrowRight, ArrowUpRight, BookOpen, Boxes, ChevronRight, CircleCheck, Clock3, FileArchive,
  FolderOpen, GraduationCap, History, ListChecks, Plus, RefreshCw, Search, Server,
  Trophy, Upload, Users, X, type LucideIcon,
} from 'lucide-react'
import { api, dateTime, useApi, type PageProps } from '../api/client'
import './Manage.css'

const Imports=lazy(()=>import('./Imports'))

export type Item = {key:string; label:string; url:string|null; add:string|null}
export type Section = {key:string; title:string; items:Item[]}
type Overview = {
  sections:Section[]; users:number; problems:number; submissions:number
  topics:{id:number; name:string}[]
  metrics:{completed:number; wait:number|null; runtime:number|null}
  runs:{state:string; count:number}[]
  log:{actor__username:string|null; action:string; target:string; created:string}[]
}
type Judge = {online:boolean; workers:number; capacity:number; queued:number; busy:number; seen:string|null}
type Preview = {title:string; count:number; tests:{batch:string; weight:number; sample:boolean}[]}
const icons:Record<string,LucideIcon> = {
  problems:BookOpen, contests:Trophy, judge:Server, people:Users, learning:GraduationCap, activity:History,
}
const states:Record<string,string> = {
  QU:'Chờ chấm', P:'Đang chuẩn bị', G:'Đang chấm', D:'Đã chấm', CE:'Lỗi biên dịch', IE:'Lỗi hệ thống', AB:'Đã hủy',
}
const number=(n:number)=>n.toLocaleString('vi-VN')
const duration=(s:number|null)=>s==null?'—':number(s)+' s'
const normalize=(s:string)=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/đ/g,'d').trim()

function Polygon({topics,onClose,onSaved}:{topics:Overview['topics'];onClose:()=>void;onSaved:(id:number)=>void}) {
  const [preview,show]=useState<Preview|null>(null)
  const [busy,lock]=useState(false)
  const [error,report]=useState('')
  async function submit(e:FormEvent<HTMLFormElement>){
    e.preventDefault()
    if(busy)return
    const data=new FormData(e.currentTarget)
    const file=data.get('file')
    if(file instanceof File && file.size>272*1024*1024){
      report('Chọn gói ZIP tối đa 272 MiB.')
      return
    }
    if(preview)data.set('confirm','yes')
    lock(true)
    report('')
    try {
      const response=await api<Preview|{id:number}>('manage/polygon',data)
      if('id' in response)onSaved(response.id)
      else show(response)
    }catch(e){report((e as Error).message)}
    finally{lock(false)}
  }
  return <Modal className="mg-polygon" title="Nhập gói Polygon" close={onClose} busy={busy}>
    <div className="mg-line">
      <h2 id="polygon-title"><FileArchive size={19}/>Nhập gói Polygon</h2>
      <UiButton variant="ghost" size="icon" className="icon" onClick={onClose} disabled={busy} aria-label="Đóng"><X size={18}/></UiButton>
    </div>
    <form onSubmit={submit} onChange={()=>{show(null);report('')}}>
      <fieldset disabled={busy}>
        <label className="field">Tệp ZIP · tối đa 272 MiB<UiInput name="file" type="file" accept=".zip" required/></label>
        <div className="mg-pair">
          <label className="field">Mã bài<UiInput name="code" required maxLength={50} placeholder="ví dụ aplusb"/></label>
          <label className="field">Chủ đề<UiNativeSelect inline name="topic" required>
            {topics.map(t=><option key={t.id} value={t.id}>{t.name}</option>)}
          </UiNativeSelect></label>
        </div>
        <label className="field">Nguồn<UiInput name="source" required maxLength={240} placeholder="Dán URL bài gốc hoặc ghi tên tài liệu"/></label>
      </fieldset>
      {preview&&<div className="mg-preview" role="status">
        <b>{preview.title} · {preview.count} test</b>
        <p>Gói sẽ được lưu dưới dạng bản nháp. Hãy bổ sung đề và kiểm chứng bộ test trước khi công bố.</p>
        <details><summary>Chi tiết bộ test</summary>
          <ol>{preview.tests.map((t,i)=><li key={i}>{t.batch?'Nhóm '+t.batch:'Độc lập'} · Trọng số {t.weight}{t.sample?' · Ví dụ':''}</li>)}</ol>
        </details>
      </div>}
      {error&&<div className="error" role="alert">{error}</div>}
      <div className="mg-actions">
        <UiButton variant="outline" size="default" type="button" className="btn" disabled={busy} onClick={onClose}>Hủy</UiButton>
        <UiButton variant="default" size="default" className="btn primary" disabled={busy||!topics.length}><Upload size={16}/>
          {busy?'Đang xử lý…':preview?'Xác nhận nhập nháp':'Kiểm tra gói'}</UiButton>
      </div>
      {!topics.length&&<p role="alert">Cần tạo chủ đề trước khi nhập bài.</p>}
    </form>
  </Modal>
}

function Directory({sections}:{sections:Section[]}) {
  const [query,search]=useState('')
  const field=useRef<HTMLInputElement>(null)
  const term=normalize(query)
  const filtered=sections.map(group=>({...group,items:group.items.filter(item=>
    normalize(group.title+' '+item.label+' '+item.key).includes(term))})).filter(group=>group.items.length)
  useEffect(()=>{
    function key(e:KeyboardEvent){
      if(e.key!=='/'||e.altKey||e.ctrlKey||e.metaKey||document.querySelector('dialog[open],[role=dialog],[role=alertdialog]'))return
      if(e.target instanceof HTMLElement&&e.target.closest('input,textarea,select,[contenteditable]'))return
      e.preventDefault()
      field.current?.focus()
    }
    window.addEventListener('keydown',key)
    return ()=>window.removeEventListener('keydown',key)
  },[])
  return <section className="mg-directory">
    <div className="mg-line">
      <h2>Chức năng quản trị</h2>
      {term&&<small role="status">{filtered.reduce((total,section)=>total+section.items.length,0)} kết quả</small>}
      <label className="mg-search">
        <Search size={16}/><UiInput type="search" aria-keyshortcuts="/" aria-label="Tìm chức năng" placeholder="Tìm chức năng…" value={query}
          ref={field} onChange={e=>search(e.target.value)} onKeyDown={e=>{
            if(e.key==='Enter'&&filtered.length){
              const item=filtered[0].items[0]
              location.href=item.url||item.add!
            }
          }}/>
        {!query&&<kbd>/</kbd>}
      </label>
    </div>
    <div className="mg-grid">
      {filtered.map(group=>{
        const Icon=icons[group.key]||Boxes
        return <section className={'mg-panel mg-'+group.key} key={group.key}>
          <h3><i><Icon size={17}/></i>{group.title}</h3>
          {group.items.map(item=><div key={item.key} className="mg-item">
            <a href={item.url||item.add!}>{item.label}<ChevronRight size={15}/></a>
            {item.add&&item.url&&<a className="mg-add" href={item.add} aria-label={'Thêm · '+item.label}
              title={'Thêm · '+item.label}><Plus size={15}/></a>}
          </div>)}
        </section>
      })}
    </div>
    {!filtered.length&&<div className="mg-panel empty" role="status">{term?<>Không tìm thấy chức năng.
      <UiButton variant="link" size="default" className="link" onClick={()=>search('')}>Xóa tìm kiếm</UiButton></>:'Tài khoản chưa được cấp quyền quản lý.'}</div>}
  </section>
}

function Operations({data}:{data:Overview}) {
  const {data:judge,error,reload}=useApi<Judge>('judge',15000)
  return <section className="mg-panel mg-ops">
    <div className="mg-line">
      <h2><Activity size={19}/>Máy chấm</h2>
      {error?<UiButton variant="link" size="default" className="link" onClick={reload}>Thử lại</UiButton>:
        <a href="#/status" className={'mg-dot '+(judge?.online?'online':'')}>{!judge?'Đang tải':judge.online?'Hoạt động':'Tạm ngừng'}</a>}
    </div>
    <div className="mg-pair">
      <div>Đang chờ<strong>{judge?.queued??'—'}</strong></div>
      <div>Đang xử lý<strong>{judge?.busy??'—'}</strong></div>
    </div>
    <div className="mg-line">Máy chấm trực tuyến<b>{judge?.workers??'—'}</b></div>
    <div className="mg-line">Chờ trung bình · 60 phút<b>{duration(data.metrics.wait)}</b></div>
    <div className="mg-line">Xử lý trung bình · 60 phút<b>{duration(data.metrics.runtime)}</b></div>
    {data.runs.length>0&&<details><summary>Thống kê mọi lượt chấm</summary>
      {data.runs.map(r=><div key={r.state} className="mg-line">{states[r.state]||r.state}<b>{number(r.count)}</b></div>)}
    </details>}
    <a className="mg-more" href="#/status">Xem trạng thái máy chấm<ArrowRight size={15}/></a>
  </section>
}

function AuditLog({data,url}:{data:Overview;url:string}) {
  return <section className="mg-panel mg-log">
    <h2><History size={18}/>Hoạt động gần đây</h2>
    {data.log.slice(0,6).map((event,i)=><div key={i} className="mg-event">
      <div className="mg-line"><b>{event.actor__username||'Hệ thống'}</b><small>{dateTime(event.created)}</small></div>
      <div>{event.action} · {event.target}</div>
    </div>)}
    {!data.log.length&&<p className="muted">Chưa có hoạt động.</p>}
    <a className="mg-more" href={url}>Xem nhật ký<ArrowRight size={15}/></a>
  </section>
}

export default function Manage(props:PageProps) {
  const {user,requireLogin,parts}=props
  const {data,error,reload}=useApi<Overview>(user?.staff?'manage':null)
  const [polygon,show]=useState(false)
  const [saved,created]=useState<number>()
  if(!user)return <SignInPrompt title="Quản trị" login={requireLogin}>Dùng tài khoản có quyền quản trị để mở các chức năng được cấp.</SignInPrompt>
  if(!user.staff)return <p className="error" role="alert">Cần quyền quản trị để mở trang này.</p>
  if(!data)return <Pending error={error} retry={reload} label="Đang tải trang quản trị…"/>
  return <AdminWorkspace sections={data.sections} {...props}>
    {parts[0]==='imports'?<Imports {...props}/>:<Dashboard {...{data,reload,polygon,show,saved,created}}/>}
  </AdminWorkspace>
}

function Dashboard({data,reload,polygon,show,saved,created}:{
  data:Overview;reload:()=>void;polygon:boolean;show:(v:boolean)=>void;saved?:number;created:(v:number)=>void
}) {
  const items=new Map(data.sections.flatMap(s=>s.items).map(item=>[item.key,item]))
  const stats=[
    ['Tài khoản',data.users,Users,'auth.user','people'],
    ['Bài tập',data.problems,BookOpen,'problems.problem','problems'],
    ['Bài nộp',data.submissions,ListChecks,'submissions.submission','contests'],
    ['Hoàn tất trong 60 phút',data.metrics.completed,Clock3,'submissions.run','judge'],
  ] as const
  const add=items.get('problems.problem')?.add
  const audit=items.get('administration.audit')?.url
  return <div className="mg">
    <header className="mg-line">
      <div><h1>Tổng quan quản trị</h1></div>
      <div className="mg-actions">
        <UiButton variant="outline" size="default" className="btn" onClick={reload} title="Làm mới" aria-label="Làm mới"><RefreshCw size={16}/></UiButton>
        {add&&<>
          <UiButton variant="outline" size="default" className="btn" onClick={()=>show(true)}><FileArchive size={16}/>Gói Polygon</UiButton>
          <UiButton asChild variant="outline"><a className="btn" href="#/imports"><FolderOpen size={16}/>Nhập đề và sinh test</a></UiButton>
          <UiButton asChild variant="default"><a className="btn primary" href={add}><Plus size={17}/>Tạo bài tập</a></UiButton>
        </>}
      </div>
    </header>
    {saved&&<div className="notice success row" role="status"><CircleCheck size={18}/>Đã tạo bản nháp #{saved}.
      {items.get('problems.problem')?.url&&<a className="link" href={'#/manage/problems.problem/'+saved}>Hoàn thiện đề bài</a>}
    </div>}
    <div className="mg-stats" role="group" aria-label="Số liệu quản trị">
      {stats.map(([label,value,Icon,key,tone])=>{
        const url=items.get(key)?.url
        const body=<><i><Icon size={20}/></i><div>{label}<strong>{number(value)}</strong></div></>
        return url?<a key={key} href={url} className={'mg-panel mg-'+tone}>{body}<ArrowUpRight size={15}/></a>
          :<div key={key} className={'mg-panel mg-'+tone}>{body}</div>
      })}
    </div>
    <div className="mg-body">
      <Directory sections={data.sections}/>
      <aside>
        <Operations data={data}/>
        {audit&&<AuditLog data={data} url={audit}/>}
      </aside>
    </div>
    {polygon&&<Polygon topics={data.topics} onClose={()=>show(false)} onSaved={id=>{created(id);show(false);reload()}}/>}
  </div>
}
