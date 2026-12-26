import { useState, type FormEvent } from 'react'
import { ArrowUpRight, Cpu, Server, Upload } from 'lucide-react'
import { api, useApi, dateTime, type PageProps } from '../api/client'

const states:Record<string,string>={pending:'Chờ duyệt',accepted:'Đã duyệt',revise:'Cần chỉnh sửa',rejected:'Từ chối'}
const links=[['auth/user','Tài khoản'],['auth/group','Nhóm quyền'],['problems/problem','Bài tập và test'],['problems/problemrevision','Phiên bản đề'],['problems/topic','Chủ đề'],['contests/contest','Cuộc thi'],['contests/entry','Thí sinh'],['teams/team','Đội thi'],['contests/announcement','Thông báo'],['submissions/station','Máy chấm'],['submissions/run','Hàng đợi'],['submissions/submission','Bài nộp'],['learning/curriculum','Nội dung học'],['discussions/comment','Thảo luận'],['problems/proposal','Đề xuất'],['rankings/ratingpolicy','Rating'],['admin/logentry','Nhật ký quản trị']]
export default function Tools({parts,user,requireLogin}:PageProps){
  const page=parts[0], status=page==='status', manage=page==='manage'
  const {data:d,error,reload}=useApi(status?'judge':user?page:null,status?10000:0)
  const [err,msg]=useState(''),[notice,note]=useState('')
  const [revision,edit]=useState<any>(null),[zip,show]=useState<any>(null)
  const [busy,lock]=useState(false)
  const submit=async (e:FormEvent<HTMLFormElement>)=>{
    e.preventDefault()
    const form=e.currentTarget, data=new FormData(form)
    lock(true);msg('');note('')
    try{
      if(manage){
        if(zip)data.set('confirm','yes')
        const r=await api('manage/polygon',data)
        if(!r.id){show(r);return}
        show(null);note('Đã tạo bản nháp #'+r.id+'. Mở mục Bài tập và test để hoàn thiện đề.')
      }else{
        await api(page,{...Object.fromEntries(data),id:revision?.id})
        edit(null);note('Đã gửi đề xuất.')
      }
      form.reset();reload()
    }catch(e){msg((e as Error).message)}finally{lock(false)}
  }
  if(!status&&!user)return <button className="btn primary" onClick={requireLogin}>Đăng nhập để tiếp tục</button>
  if(!d)return <div className={error?'error':'empty'}>{error||'Đang tải…'}</div>
  const feedback=<>{err&&<div className="error">{err}</div>}{notice&&<div className="notice">{notice}</div>}</>
  if(status)return <div className="stack">
    <div className="page-head"><h1 className="row"><Server/>Máy chấm</h1><span className={'badge '+(d.online?'level0':'level2')}>{d.online?'Đang hoạt động':'Tạm ngừng'}</span></div>
    <div className="metrics"><div>Đang chờ<strong>{d.queued}</strong></div><div>Đang xử lý<strong>{d.busy}</strong></div><div>Kết nối gần nhất<strong>{d.seen?dateTime(d.seen):'—'}</strong></div></div>
    <section className="card stack"><h2 className="row"><Cpu size={20}/>Môi trường hỗ trợ</h2>
      {Object.entries(d.languages).map(([k,v])=><div className="row between" key={k}>{String(v)}<span className="badge">{k}</span></div>)}
      <p>Tối đa 64 KiB mã nguồn và 16 KiB dữ liệu chạy thử.</p>
    </section>
  </div>
  if(!manage)return <div className="stack">
    <h1>Đề xuất bài tập và nhãn</h1>
    <div className="split">
      <form key={revision?.id||'new'} className="card stack" onSubmit={submit}>
        <h2>{revision?'Chỉnh sửa đề xuất':'Đề xuất mới'}</h2>
        <label className="field">Tiêu đề<input name="subject" maxLength={160} required defaultValue={revision?.subject}/></label>
        <label className="field">Nội dung<textarea name="body" placeholder="Ghi rõ mã bài, nguồn tài liệu và nhãn đề xuất…" maxLength={8000} rows={8} required defaultValue={revision?.body}/></label>
        <button className="btn primary" disabled={busy}>Gửi đề xuất</button>
        {revision&&<button type="button" className="btn" onClick={()=>edit(null)}>Hủy</button>}{feedback}
      </form>
      <div className="stack"><h2>Đề xuất đã gửi</h2>
        {!d.items.length&&<p className="muted">Chưa có đề xuất.</p>}
        {d.items.map((p:any)=><section key={p.id} className="card stack"><div className="row between"><b>{p.subject}</b><span className="badge">{states[p.state]}</span></div>
          <small>{dateTime(p.updated)}</small><div className="prose">{p.body}</div>
          {p.feedback&&<p className="notice">{p.feedback}</p>}
          {p.state==='revise'&&<button onClick={()=>edit(p)} className="btn">Chỉnh sửa</button>}</section>)}
      </div>
    </div>
  </div>
  return <div className="stack">
    <div className="page-head"><h1>Quản trị KTDOJ</h1><a className="btn primary" href="/admin/">Mở trang quản trị<ArrowUpRight size={16}/></a></div>
    <div className="metrics"><div>Tài khoản<strong>{d.users}</strong></div><div>Bài tập<strong>{d.problems}</strong></div><div>Bài nộp<strong>{d.submissions}</strong></div></div>
    <div className="card row">{user?.permissions.includes("problems.add_problem")&&<a className="btn primary" href="#/imports">Nhập đề từ URL</a>}{links.filter(([url])=>user?.permissions.includes(url.replace('/','.view_'))).map(([url,v])=><a className="btn" key={url} href={'/admin/'+url+'/'}>{v}</a>)}</div>
    <div className="split">
      {user?.permissions.includes('problems.add_problem')&&<form className="card stack" onSubmit={submit} onChange={()=>show(null)}>
        <h2>Nhập gói Polygon</h2>
        <label className="field">Tệp ZIP<input name="file" type="file" accept=".zip" required/></label>
        <label className="field">Mã bài<input name="code" required maxLength={50}/></label>
        <label className="field">Nguồn<input name="source" required maxLength={240}/></label>
        <label className="field">Chủ đề<select name="topic" required>{d.topics.map((t:any)=><option key={t.id} value={t.id}>{t.name}</option>)}</select></label>
        {zip&&<div className="notice"><strong>{zip.title} · {zip.count} test</strong>
          <p>Checker chuẩn · Cần bổ sung nội dung đề và kiểm chứng bộ test trước khi công bố.</p>
          {zip.tests.map((t:any,i:number)=><div key={i}>#{i+1} · {t.batch?'Nhóm '+t.batch:'Độc lập'} · Trọng số {t.weight}{t.sample?' · Ví dụ':''}</div>)}
        </div>}
        <button className="btn primary" disabled={busy}><Upload size={16}/>{zip?'Xác nhận nhập nháp':'Kiểm tra gói'}</button>{feedback}
      </form>}
      <div className="card stack"><h2>Lượt chấm</h2>
        <div className="row">{d.runs.map((r:any)=><span key={r.state} className="badge">{r.state} · {r.count}</span>)}</div>
        <h3>Trong 60 phút qua</h3>
        <p>{d.metrics.completed} lượt hoàn tất · Chờ trung bình {d.metrics.wait??'—'} s · Xử lý trung bình {d.metrics.runtime??'—'} s</p>
        <a className="link" href="#/status">Xem máy chấm</a>
        <h2>Nhật ký gần đây</h2>{d.log.map((r:any,i:number)=><div key={i}><small>{dateTime(r.created)} · {r.actor__username}</small><p>{r.action} · {r.target}</p></div>)}
      </div>
    </div>
  </div>
}
