import {Input as UiInput} from '@/components/ui/input'
import {Textarea as UiTextarea} from '@/components/ui/textarea'
import {Button as UiButton} from '@/components/ui/button'
import {Badge as UiBadge} from '@/components/ui/badge'
import { Pending, SignInPrompt } from '../Feedback'
import { useState, type FormEvent } from 'react'
import { Cpu, Server } from 'lucide-react'
import { api, useApi, dateTime, type PageProps } from '../api/client'

const states:Record<string,string>={pending:'Chờ duyệt',accepted:'Đã duyệt',revise:'Cần chỉnh sửa',rejected:'Từ chối'}
export default function Tools({parts,user,requireLogin}:PageProps){
  const page=parts[0], status=page==='status'
  const {data:d,error,reload}=useApi(status?'judge':user?page:null,status?10000:0)
  const [err,msg]=useState(''),[notice,note]=useState('')
  const [revision,edit]=useState<any>(null)
  const [busy,lock]=useState(false)
  const submit=async (e:FormEvent<HTMLFormElement>)=>{
    e.preventDefault()
    const form=e.currentTarget, data=new FormData(form)
    lock(true);msg('');note('')
    try{
      await api(page,{...Object.fromEntries(data),id:revision?.id})
      edit(null);note('Đã gửi đề xuất.')
      form.reset();reload()
    }catch(e){msg((e as Error).message)}finally{lock(false)}
  }
  if(!status&&!user)return <SignInPrompt title="Đề xuất bài tập và nhãn" login={requireLogin}>
    Gửi đề bài, nguồn tài liệu hoặc nhãn cần bổ sung và theo dõi phản hồi của quản trị viên.
  </SignInPrompt>
  if(!d)return <Pending error={error} retry={reload} label={status?'Đang kiểm tra máy chấm…':'Đang tải đề xuất…'}/>
  const feedback=<>{err&&<div role="alert" className="error">{err}</div>}{notice&&<div role="status" className="notice success">{notice}</div>}</>
  if(status)return <div className="stack judge-status">
    <div className="page-head"><h1 className="row"><Server/>Máy chấm</h1><UiBadge variant="ghost" className={'badge '+(d.online?'level0':'level2')}>{d.online?'Đang hoạt động':'Tạm ngừng'}</UiBadge></div>
    <div className="metrics"><div>Máy trực tuyến<strong>{d.workers??'—'}</strong></div><div>Đang chờ<strong>{d.queued}</strong></div><div>Đang xử lý<strong>{d.busy}</strong></div></div>
    <section className="card stack"><h2 className="row"><Cpu size={20}/>Môi trường hỗ trợ</h2>
      <small>Kết nối gần nhất · {d.seen?dateTime(d.seen):'—'}{d.capacity&&' · Tối đa '+d.capacity+' lượt chờ và đang chấm'}</small>
      <dl className="judge-languages">
        {Object.entries(d.languages).map(([k,v])=><div key={k}><dt>{String(v)}</dt><dd>{k}</dd></div>)}
      </dl>
      <p>Tối đa 64 KiB mã nguồn và 16 KiB dữ liệu chạy thử.</p>
    </section>
  </div>
  return <div className="stack">
    <h1>Đề xuất bài tập và nhãn</h1>
    <div className="split">
      <form key={revision?.id||'new'} className="card stack" onSubmit={submit}>
        <h2>{revision?'Chỉnh sửa đề xuất':'Đề xuất mới'}</h2>
        <label className="field">Tiêu đề<UiInput name="subject" maxLength={160} required defaultValue={revision?.subject}/></label>
        <label className="field">Nội dung<UiTextarea name="body" placeholder="Ghi rõ mã bài, nguồn tài liệu và nhãn đề xuất…" maxLength={8000} rows={8} required defaultValue={revision?.body}/></label>
        <UiButton variant="default" size="default" className="btn primary" disabled={busy} aria-busy={busy}>{busy?'Đang gửi…':'Gửi đề xuất'}</UiButton>
        {revision&&<UiButton variant="outline" size="default" type="button" className="btn" onClick={()=>edit(null)}>Hủy</UiButton>}{feedback}
      </form>
      <div className="stack"><h2>Đề xuất đã gửi</h2>
        {!d.items.length&&<p className="muted">Chưa có đề xuất.</p>}
        {d.items.map((p:any)=><section key={p.id} className="card stack"><div className="row between"><b>{p.subject}</b><UiBadge variant="secondary" className="badge">{states[p.state]}</UiBadge></div>
          <small>{dateTime(p.updated)}</small><div className="prose">{p.body}</div>
          {p.feedback&&<p className="notice">{p.feedback}</p>}
          {p.state==='revise'&&<UiButton variant="outline" size="default" onClick={()=>edit(p)} className="btn">Chỉnh sửa</UiButton>}</section>)}
      </div>
    </div>
  </div>
}
