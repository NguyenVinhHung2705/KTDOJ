import {Input as UiInput} from '@/components/ui/input'
import {Button as UiButton} from '@/components/ui/button'
import {Textarea as UiTextarea} from '@/components/ui/textarea'
import {ask} from '@/components/Confirm'
import { Pending } from '../Feedback'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { api, useApi, dateTime, type PageProps } from '../api/client'
import { Attachment } from './DocumentReader'
import { CalendarDays, Plus, Search, UserRound } from 'lucide-react'
import './Knowledge.css'

type Post = { id:number; title:string; content:string; author:string; created:string; filename:string; can_delete:boolean }

function PostContent({text}:{text:string}) {
  const paragraph=useRef<HTMLParagraphElement>(null)
  const [expanded,setExpanded]=useState(false)
  const [clipped,setClipped]=useState(false)
  useEffect(()=>{
    if(expanded) return
    const node=paragraph.current!
    const observer=new ResizeObserver(()=>setClipped(node.scrollHeight>node.clientHeight+1))
    observer.observe(node)
    return ()=>observer.disconnect()
  },[expanded])
  return <div className="knowledge-content">
    <p ref={paragraph} className={expanded?'':'excerpt'}>{text}</p>
    {clipped&&<UiButton variant="embedded" size="embedded" className="link" aria-expanded={expanded}
      onClick={()=>setExpanded(!expanded)}>{expanded?'Thu gọn':'Xem thêm'}</UiButton>}
  </div>
}

function PostDetails({post}:{post:Post}) {
  return <>
    <header>
      <h2>{post.title}</h2>
      <div className="knowledge-meta">
        <span><UserRound size={15}/>{post.author}</span>
        <time dateTime={post.created}><CalendarDays size={15}/>{dateTime(post.created)}</time>
      </div>
    </header>
    {post.content&&<PostContent text={post.content}/>}
  </>
}

export default function Knowledge({ user }: PageProps) {
  const [query, setQuery] = useState('')
  const [term, setTerm] = useState('')
  useEffect(()=>{
    const timer=setTimeout(()=>setTerm(query.trim()),250)
    return ()=>clearTimeout(timer)
  },[query])
  const { data, error, reload } = useApi<{can_share:boolean; posts:Post[]}>('knowledge?q='+encodeURIComponent(term))
  // Keep the form (including its FileList) mounted while a search is in flight.
  const [allowed, setAllowed] = useState(false)
  const canShare = user?.admin && allowed
  const [composing, setComposing] = useState(false)
  useEffect(()=>{
    if(data) setAllowed(data.can_share)
  },[data])
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [failure, setFailure] = useState('')
  async function submit(event:FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const body = new FormData(form)
    const file = body.get('file') as File
    setMessage('')
    setFailure('')
    if (file?.size > 8*1024*1024) { setFailure('Tệp tối đa 8 MB.'); return }
    if (!file?.size) body.delete('file')
    setBusy(true)
    try {
      await api('knowledge', body)
      form.reset()
      setComposing(false)
      setQuery('')
      setTerm('')
      reload()
      setMessage('Đã chia sẻ kiến thức.')
    }
    catch(e) { setFailure((e as Error).message) }
    finally { setBusy(false) }
  }
  async function remove(post:Post) {
    if (!await ask('Xóa bài chia sẻ “'+post.title+'”?')) return
    setMessage('')
    setFailure('')
    try { await api('knowledge/'+post.id+'/delete', {}); reload(); setMessage('Đã xóa bài chia sẻ.') }
    catch(e) { setFailure((e as Error).message) }
  }
  return <section className="knowledge">
    <div className="page-head"><div><h1>Chia sẻ kiến thức</h1>
      <p>Đọc bài viết, xem trước tài liệu hoặc tải bản gốc.</p></div>
      <div className="knowledge-tools">
        <label className="search"><Search size={18}/><UiInput type="search" aria-label="Tìm bài chia sẻ" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Tên bài hoặc nội dung"/></label>
        {canShare&&<UiButton variant="default" size="default" className="btn primary" aria-expanded={composing} aria-controls="knowledge-form"
          onClick={()=>setComposing(!composing)}>{composing?'Thu gọn':<><Plus size={17}/>Chia sẻ tài liệu</>}</UiButton>}
      </div>
    </div>
    {error&&<Pending error={error} retry={reload}/>}
    {canShare&&<form aria-busy={busy} id="knowledge-form" hidden={!composing} className="panel knowledge-form" onSubmit={submit}>
      <h2>Chia sẻ tài liệu mới</h2>
      <label>Tiêu đề<UiInput name="title" required maxLength={200}/></label>
      <label>Nội dung<UiTextarea name="content" rows={6} maxLength={30000}/></label>
      <label>Tệp đính kèm<input type="file" name="file" accept=".pdf,.txt,.md,.docx,.xlsx,.pptx,.zip"/></label>
      <small>PDF, TXT, MD, DOCX, XLSX, PPTX hoặc ZIP. Tối đa 8 MB mỗi bài.</small>
      <UiButton variant="default" size="default" className="btn primary" disabled={busy}>{busy?'Đang đăng…':'Đăng chia sẻ'}</UiButton>
    </form>}
    {failure&&<div role="alert" className="error">{failure}</div>}
    {message&&<div role="status" className="notice success">{message}</div>}
    {!data&&!error&&<Pending label="Đang tải tài liệu…"/>}
    {!!data?.posts.length&&term&&<div className="row between">
      <small role="status">{data.posts.length} bài phù hợp</small>
      <UiButton variant="link" size="default" className="link" onClick={()=>setQuery('')}>Xóa tìm kiếm</UiButton>
    </div>}
    {data?.posts.length===0&&<div className="card empty" role="status"><p>Chưa có bài chia sẻ phù hợp.</p>
      {query&&<UiButton variant="link" size="default" className="link" onClick={()=>setQuery('')}>Xóa tìm kiếm</UiButton>}</div>}
    {!!data?.posts.length&&<div className="knowledge-grid">
      {data.posts.map(post=><article className="panel knowledge-post" key={post.id}>
        {post.filename?
          <Attachment id={post.id} filename={post.filename} title={post.title} author={post.author} viewer={user?.id}>
            <PostDetails post={post}/>
          </Attachment>:<PostDetails post={post}/>}
        {canShare&&post.can_delete&&<UiButton variant="link" size="default" className="link" onClick={()=>remove(post)}>Xóa bài chia sẻ</UiButton>}
      </article>)}
    </div>}
  </section>
}
