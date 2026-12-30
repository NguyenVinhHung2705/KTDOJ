import { Badge as UiBadge } from '@/components/ui/badge'
import {Table as UiTable} from '@/components/ui/table'
import {Button as UiButton} from '@/components/ui/button'
import {Input as UiInput} from '@/components/ui/input'
import { Pending } from '../Feedback'
import { useState } from 'react'
import { diffLines } from 'diff'
import { ArrowLeft, ArrowRight, History, RefreshCw, Share2 } from 'lucide-react'
import { api, dateTime, type PageProps } from '../api/client'
import { advice, useResult, Verdict, names } from './Result'
import SubmissionFeed, { GradingProgress, languageName, memorySize, score } from './SubmissionFeed'
import { extensionFor } from './languages'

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
  const filters=location.hash.split('?')[1]
  const back='#/submissions'+(filters?'?'+filters:'')
  if(!s)return <Pending error={error} retry={reload} label="Đang tải bài nộp…">
    <a className="link" href={back}>Danh sách bài nộp</a>
  </Pending>
  const live=['QU','P','G'].includes(s.state)
  const reason=advice[s.verdict]
  const problem='#/problem/'+encodeURIComponent(s.code)+(s.entry?'/'+s.entry:'')
  const groups=new Map<string,{points:number;maximum:number}>()
  if(s.subtasks&&s.state==='D')for(const c of s.cases){
    groups.set(c.batch,{points:Math.min(groups.get(c.batch)?.points??c.maximum,c.points),maximum:c.maximum})
  }
  return <div className="stack">
    <div className="row between">
      <a href={problem} className="link"><ArrowLeft size={16}/>{s.title}</a>
      <a className="link" href={back}><History size={16}/>Danh sách bài nộp</a></div>
    <div className="card stack"><h1>{s.preview?'Chạy thử':'Bài nộp'} #{s.id}</h1>
      {s.frozen?<p className="notice">Kết quả đang đóng băng.</p>:<>
        <div className="row between"><div className="row"><Verdict item={s}/><b>{names[s.verdict]}</b>
          {s.exam&&<a className="link" href={'#/contests/'+s.exam.contest+(s.exam.virtual?'/virtual':'')}>{s.exam.title}</a>}
        </div><div className="muted"><a className="link" href={'#/profile/'+encodeURIComponent(s.user)}>{s.user}</a> · {languageName(s.language)} · {dateTime(s.created)} · v{s.version} · Lượt #{s.run}{s.finished&&' · Chấm xong '+dateTime(s.finished)}</div></div>
        {s.progress&&<GradingProgress progress={s.progress} rejudging={s.rejudging}/>}
        {s.mine&&!live&&!s.rejudging&&<div className={'next-step'+(s.verdict==='AC'?' solved':'')} role="status">
          <span>{s.verdict==='AC'?'Đã giải đúng bài này.':reason||(s.preview?'Chạy thử không tính điểm. Bạn có thể tiếp tục viết mã và nộp bài.':'Bạn có thể quay lại đề để kiểm tra mã.')}</span>
          {s.verdict==='AC'?<UiButton asChild variant="outline"><a className="btn" href={s.exam?'#/contests/'+s.exam.contest+(s.exam.virtual?'/virtual':''):'#/problems'}>
            {s.exam?'Trở về cuộc thi':'Chọn bài tiếp theo'}<ArrowRight size={15}/></a></UiButton>:
            <UiButton asChild variant="outline"><a className="btn" href={s.verdict==='IE'?'#/status':problem+'?editor=1'}>
              {s.verdict==='IE'?'Xem máy chấm':'Quay lại viết mã'}<ArrowRight size={15}/></a></UiButton>}
        </div>}
        <div className="metrics">
          {[[s.exam?'Điểm lượt thi · '+s.exam.format:'Điểm',score(s)],['Thời gian',s.seconds==null?'—':s.seconds.toFixed(3)+' s'],['Bộ nhớ',memorySize(s.memory)]].map(([label,v])=><div key={label}>{label}<strong>{v}</strong></div>)}
        </div>
        {s.exam&&<p>Điểm gốc của bài · {score({...s,exam:null})}{s.exam.format==='IOI'&&' · Bảng thi lấy điểm cao nhất của từng nhóm qua các lượt.'}</p>}
        {groups.size>0&&<div className="row"><b>Điểm gốc theo subtask</b>
          {[...groups].map(([name,g])=><UiBadge variant="ghost" key={name} className={'badge '+(g.points?'level0':'level2')}>{name} · {score(g)}</UiBadge>)}
        </div>}
        {s.output&&<pre>{s.output}</pre>}
        {s.history?.length>1&&<details><summary>Lịch sử chấm</summary>
          {s.history.map((r:any)=><p key={r.id}>#{r.id} · {dateTime(r.finished||r.created)} · {r.verdict||names[r.state]||r.state}{r.id===s.run?' · Đang hiển thị':''}</p>)}
        </details>}
        {s.cases.length>0&&<div className="table-wrap case-results" role="region" aria-label="Kết quả từng test" tabIndex={0}><UiTable embedded><thead><tr><th>Test</th><th>Nhóm</th><th>Kết quả</th><th>Điểm thô</th><th>Thời gian</th><th>Bộ nhớ</th></tr></thead>
          <tbody>{s.cases.map((c:any)=><tr key={c.position}><td>#{c.position}</td><td>{c.batch||'—'}</td><td><Verdict item={c}/></td><td><span>Điểm thô </span>{score(c)}</td><td><span>Thời gian </span>{c.seconds.toFixed(3)} s</td><td><span>Bộ nhớ </span>{c.memory} KiB</td></tr>)}</tbody>
        </UiTable></div>}
        <div className="row">
          {s.mine&&!s.entry&&!s.preview&&<UiButton variant="outline" size="default" className="btn" onClick={()=>action('share')}><Share2 size={16}/>{s.shared?'Dừng chia sẻ mã nguồn':'Chia sẻ mã nguồn'}</UiButton>}
          {user?.permissions.includes('submissions.rejudge')&&!s.preview&&<UiButton variant="outline" size="default" disabled={live||s.rejudging} className="btn" onClick={()=>action('again')}><RefreshCw size={16}/>Chấm lại</UiButton>}
          <UiButton asChild variant="outline"><a className="btn" href={s.exam?'#/contests/'+s.exam.contest+(s.exam.virtual?'/virtual':''):'#/learn'}>{s.entry?'Cuộc thi':'Xem tiến độ học'}<ArrowRight size={16}/></a></UiButton>
        </div>
      </>}
    </div>
    {s.source!=null&&<section className="card stack">
      <div className="row between"><h2>{s.filename||'Mã nguồn'}</h2><div className="row">
        <UiInput type="number" min="1" placeholder="Mã bài nộp khác" aria-label="Mã bài nộp khác" value={id} onChange={e=>{change(e.target.value);compare(null)}}/>
        <UiButton variant="outline" size="default" disabled={!id} className="btn" onClick={()=>action('diff')}>So sánh</UiButton>
      </div></div>
      <UiButton variant="link" size="default" className="link" onClick={()=>{
        const blob=new Blob([s.source],{type:'text/plain;charset=utf-8'})
        const a=document.createElement('a')
        a.href=URL.createObjectURL(blob)
        a.download=s.filename||(s.code+'-'+s.id+extensionFor(s.language))
        a.click()
        setTimeout(()=>URL.revokeObjectURL(a.href),1000)
      }}>Tải mã nguồn</UiButton>
      {other?<><small>#{other.id} → #{s.id} · Đỏ là dòng xóa, xanh là dòng thêm</small><pre>{diffLines(other.source,s.source).map((p,i)=><span key={i} className={p.added?'added':p.removed?'removed':''}>{p.value}</span>)}</pre></>:<pre>{s.source}</pre>}
    </section>}
    {err&&<div role="alert" className="error">{err}</div>}
  </div>
}

export default function Submissions(props:PageProps) {
  return props.parts[0]==='submission' ? <Details {...props}/> : <SubmissionFeed {...props}/>
}
