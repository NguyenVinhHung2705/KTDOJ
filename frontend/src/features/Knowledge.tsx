import { useEffect, useState, type FormEvent } from 'react'
import { api, useApi, dateTime, type PageProps } from '../api/client'
import { Attachment } from './DocumentReader'
import { Search } from 'lucide-react'
import './Knowledge.css'

type Post = { id:number; title:string; content:string; author:string; created:string; filename:string; can_delete:boolean }

export default function Knowledge({ user, requireLogin }: PageProps) {
  const [query, setQuery] = useState('')
  const [term, setTerm] = useState('')
  useEffect(()=>{
    const timer=setTimeout(()=>setTerm(query.trim()),250)
    return ()=>clearTimeout(timer)
  },[query])
  const { data, error, reload } = useApi<{can_share:boolean; posts:Post[]}>('knowledge?q='+encodeURIComponent(term))
  // Keep the form (including its FileList) mounted while a search is in flight.
  const [canShare, setCanShare] = useState(false)
  useEffect(()=>{
    if(data) setCanShare(data.can_share)
  },[data])
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  async function submit(event:FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const body = new FormData(form)
    const file = body.get('file') as File
    if (file?.size > 8*1024*1024) { setMessage('Tệp tối đa 8 MB.'); return }
    if (!file?.size) body.delete('file')
    setBusy(true); setMessage('')
    try { await api('knowledge', body); form.reset(); setQuery(''); setTerm(''); reload(); setMessage('Đã chia sẻ kiến thức.'); }
    catch(e) { setMessage((e as Error).message) }
    finally { setBusy(false) }
  }
  async function remove(post:Post) {
    if (!window.confirm('Xóa bài chia sẻ “'+post.title+'”?')) return
    try { await api('knowledge/'+post.id+'/delete', {}); reload() }
    catch(e) { setMessage((e as Error).message) }
  }
  return <section className="knowledge">
    <div className="page-head"><div><h1>Chia sẻ kiến thức</h1>
      <p>Bài viết và tài liệu học tập từ giảng viên và ban quản trị.</p></div>
      {!user&&<button className="link" onClick={requireLogin}>Giảng viên đăng nhập</button>}
    </div>
    <label className="search"><Search size={18}/><input type="search" aria-label="Tìm bài chia sẻ" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Tên bài hoặc nội dung"/></label>
    {error&&<p className="error" role="alert">{error} <button className="link" onClick={reload}>Thử lại</button></p>}
    {canShare&&<form className="panel knowledge-form" onSubmit={submit}>
      <h2>Chia sẻ tài liệu mới</h2>
      <label>Tiêu đề<input name="title" required maxLength={200}/></label>
      <label>Nội dung<textarea name="content" rows={6} maxLength={30000}/></label>
      <label>Tệp đính kèm<input type="file" name="file" accept=".pdf,.txt,.md,.docx,.xlsx,.pptx,.zip"/></label>
      <small>PDF, TXT, MD, DOCX, XLSX, PPTX hoặc ZIP. Tối đa 8 MB mỗi bài.</small>
      <button className="btn primary" disabled={busy}>{busy?'Đang đăng…':'Đăng chia sẻ'}</button>
    </form>}
    {message&&<p role="status">{message}</p>}
    {!data&&!error&&<p>Đang tải…</p>}
    {data?.posts.length===0&&<div className="card empty"><p>Chưa có bài chia sẻ phù hợp.</p>
      {query&&<button className="link" onClick={()=>setQuery('')}>Xóa tìm kiếm</button>}</div>}
    {data?.posts.map(post=><article className="panel knowledge-post" key={post.id}>
      <header><h2>{post.title}</h2><small>{post.author} · {dateTime(post.created)}</small></header>
      {post.content&&<p>{post.content}</p>}
      {post.filename&&<Attachment id={post.id} filename={post.filename}/>}
      {post.can_delete&&<button className="link" onClick={()=>remove(post)}>Xóa bài chia sẻ</button>}
    </article>)}
  </section>
}
