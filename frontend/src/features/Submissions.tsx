import { useState } from 'react'
import { diffLines } from 'diff'
import { ArrowLeft, ArrowRight, History, RefreshCw, Share2 } from 'lucide-react'
import { api, useApi, dateTime, type PageProps } from '../api/client'
import { useResult, Verdict, names } from './Result'

const score=(s:any)=>{
  const result=s.exam??s
  return result.points==null?'—':result.points+' / '+result.maximum
}
function Details({parts,user}:PageProps){
  const {data:s,error,reload}=useResult(Number(parts[1]))
  const [err,msg]=useState(''), [other,compare]=useState<any>(null)
  const [id,change]=useState('')
  const action=async (op:string)=>{
    msg('')
    try {
      if(op==='diff'){
        compare(null)
        const result=await api('submissions/'+id)
        if(result.source==null)throw Error('Bạn chưa có quyền xem mã nguồn này.')
        compare(result)
      } else {
        await api('submissions/'+s.id+(op==='again'?'/rejudge':''),op==='again'?{}:{shared:!s.shared})
        reload()
      }
    } catch(e){msg((e as Error).message)}
  }
  if(!s)return <div className={error?'error':'empty'}>{error||'Đang tải bài nộp…'}</div>
  const live=['QU','P','G'].includes(s.state)
  return <div className="stack">
    <div className="row between">
      <a href={'#/problem/'+s.code+(s.entry?'/'+s.entry:'')} className="link"><ArrowLeft size={16}/>{s.title}</a>
      <a className="link" href="#/submissions"><History size={16}/>Lịch sử nộp</a></div>
    <div className="card stack"><h1>{s.preview?'Chạy thử':'Bài nộp'} #{s.id}</h1>
      {s.frozen?<p className="notice">Kết quả đang đóng băng.</p>:<>
        <div className="row between"><div className="row"><Verdict item={s}/><b>{names[s.verdict]}</b>
          {s.rejudging&&<span>Đang chấm lại…</span>}
        </div><div className="muted">{s.user} · {s.language} · {dateTime(s.created)} · v{s.version} · Lượt #{s.run}{s.finished&&' · Chấm xong '+dateTime(s.finished)}</div></div>
        <div className="metrics">
          {[[s.exam?'Điểm lượt thi · '+s.exam.format:'Điểm',score(s)],['Thời gian',s.seconds==null?'—':s.seconds.toFixed(3)+' s'],['Bộ nhớ',s.memory==null?'—':s.memory+' KiB']].map(([label,v])=><div key={label}>{label}<strong>{v}</strong></div>)}
        </div>
        {s.exam&&<p>Điểm gốc của bài · {score({...s,exam:null})}{s.exam.format==='IOI'&&' · Bảng thi lấy điểm cao nhất của từng nhóm qua các lượt.'}</p>}
        {s.output&&<pre>{s.output}</pre>}
        {s.history?.length>1&&<details><summary>Lịch sử chấm</summary>
          {s.history.map((r:any)=><p key={r.id}>#{r.id} · {dateTime(r.finished||r.created)} · {r.verdict||names[r.state]||r.state}{r.id===s.run?' · Đang hiển thị':''}</p>)}
        </details>}
        {s.cases.length>0&&<div className="table-wrap"><table><thead><tr><th>Test</th><th>Nhóm</th><th>Kết quả</th><th>Điểm thô</th><th>Thời gian</th><th>Bộ nhớ</th></tr></thead>
          <tbody>{s.cases.map((c:any)=><tr key={c.position}><td>#{c.position}</td><td>{c.batch||'—'}</td><td><Verdict item={c}/></td><td>{score(c)}</td><td>{c.seconds.toFixed(3)} s</td><td>{c.memory} KiB</td></tr>)}</tbody>
        </table></div>}
        <div className="row">
          {s.mine&&!s.entry&&!s.preview&&<button className="btn" onClick={()=>action('share')}><Share2 size={16}/>{s.shared?'Dừng chia sẻ mã nguồn':'Chia sẻ mã nguồn'}</button>}
          {user?.permissions.includes('submissions.rejudge')&&!s.preview&&<button disabled={live||s.rejudging} className="btn" onClick={()=>action('again')}><RefreshCw size={16}/>Chấm lại</button>}
          <a className="btn primary" href={s.exam?'#/contests/'+s.exam.contest+(s.exam.virtual?'/virtual':''):'#/learn'}>{s.entry?'Cuộc thi':'Xem tiến độ học'}<ArrowRight size={16}/></a>
        </div>
      </>}
    </div>
    {s.source!=null&&<section className="card stack">
      <div className="row between"><h2>{s.filename||'Mã nguồn'}</h2><div className="row">
        <input type="number" min="1" placeholder="Mã bài nộp khác" aria-label="Mã bài nộp khác" value={id} onChange={e=>{change(e.target.value);compare(null)}}/>
        <button disabled={!id} className="btn" onClick={()=>action('diff')}>So sánh</button>
      </div></div>
      <button className="link" onClick={()=>{
        const blob=new Blob([s.source],{type:'text/plain;charset=utf-8'})
        const a=document.createElement('a')
        a.href=URL.createObjectURL(blob)
        a.download=s.filename||(s.code+'-'+s.id+(s.language==='PY3'?'.py':'.cpp'))
        a.click()
        setTimeout(()=>URL.revokeObjectURL(a.href),1000)
      }}>Tải mã nguồn</button>
      {other?<><small>#{other.id} → #{s.id} · Đỏ là dòng xóa, xanh là dòng thêm</small><pre>{diffLines(other.source,s.source).map((p,i)=><span key={i} className={p.added?'added':p.removed?'removed':''}>{p.value}</span>)}</pre></>:<pre>{s.source}</pre>}
    </section>}
    {err&&<div role="alert" className="error">{err}</div>}
  </div>
}

export default function Submissions(props:PageProps) {
  const {parts,user}=props
  const [mine,own]=useState(!!user), [best,order]=useState(false)
  const [problem,code]=useState(parts[1]||''), [username,name]=useState(''), [verdict,select]=useState('')
  const query=new URLSearchParams({problem,username:mine?'':username,mine:mine?'1':'0',verdict,best:best?'1':'0'})
  const {data,error}=useApi(parts[0]==='submissions'?'submissions?'+query.toString():null,7000)
  if(parts[0]==='submission')return <Details {...props}/>
  return <div className="stack">
    <div className="page-head"><h1>Bài nộp</h1>{data?.items.length===100&&<small>Đang hiển thị 100 kết quả đầu tiên.</small>}</div>
    <section className="card stack">
      {user&&<div className="tabs"><button className={mine?'active':''} onClick={()=>own(true)}>Của tôi</button>
        <button className={!mine?'active':''} onClick={()=>own(false)}>Công khai</button></div>}
      <div className="row">
        <input className="grow" value={problem} placeholder="Mã bài tập" aria-label="Mã bài tập" onChange={e=>code(e.target.value)}/>
        {!mine&&<input className="grow" placeholder="Tên đăng nhập" aria-label="Tên đăng nhập" value={username} onChange={e=>name(e.target.value)}/>}
        <select aria-label="Kết quả" value={verdict} onChange={e=>select(e.target.value)}><option value="">Mọi kết quả</option>{Object.keys(names).slice(3).filter(x=>x!=='RUN').map(x=><option value={x} key={x}>{x} · {names[x]}</option>)}</select>
        <select aria-label="Sắp xếp" value={best?'1':'0'} onChange={e=>order(e.target.value==='1')}><option value="0">Mới nhất</option><option value="1">Tốt nhất</option></select>
      </div>
      {error&&<div className="error">{error}</div>}
      <div className="table-wrap"><table><thead><tr><th>Mã</th><th>Bài tập</th><th>Người nộp</th><th>Ngôn ngữ</th><th>Kết quả</th><th>Điểm</th><th>Thời điểm nộp</th></tr></thead>
        <tbody>{data?.items.map((s:any)=><tr key={s.id}>
          <td><a className="link" href={'#/submission/'+s.id}>#{s.id}</a></td>
          <td><a href={'#/submission/'+s.id}>{s.title}{s.entry?' · Thi':''}</a></td>
          <td><a href={'#/profile/'+s.user}>{s.user}</a></td><td>{s.language}</td>
          <td><Verdict item={s}/></td><td>{score(s)}</td><td>{dateTime(s.created)}</td>
        </tr>)}</tbody></table></div>
      {data&&!data.items.length&&<div className="empty">Chưa có bài nộp phù hợp.</div>}
    </section>
  </div>
}
