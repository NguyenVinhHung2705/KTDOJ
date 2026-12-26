import { useState } from 'react'
import { Flame, CalendarDays, Award, Trophy, Route } from 'lucide-react'
import { useApi, dateTime, type PageProps } from '../api/client'

type Event={contest:number;title:string;end:string;rank:number;rating:number;performance:number}
function Chart({rows}:{rows:Event[]}) {
  if(!rows.length)return <p className="muted">Chưa có kết quả thi chính thức tính Rating.</p>
  const lo=Math.min(...rows.map(r=>r.rating)),hi=Math.max(...rows.map(r=>r.rating))
  const points=rows.map((r,i)=>[rows.length>1?18+564*i/(rows.length-1):300,hi===lo?70:125-110*(r.rating-lo)/(hi-lo)])
  return <>
    <svg viewBox="0 0 600 145" role="img" aria-label="Biểu đồ Rating theo cuộc thi">
      {[15,70,125].map(y=><path key={y} d={'M0 '+y+'h600'} stroke="var(--line)"/>)}
      <polyline fill="none" stroke="var(--brand)" strokeWidth="3" points={points.map(p=>p.join(',')).join(' ')}/>
      {points.map(([x,y],i)=><circle key={i} cx={x} cy={y} r="5" fill="var(--brand)"><title>{rows[i].title} · {rows[i].rating}</title></circle>)}
    </svg>
    <div className="table-wrap"><table><thead><tr><th>Kỳ thi</th><th>Hạng</th><th>Rating</th><th>Thay đổi</th></tr></thead><tbody>
      {rows.map((r,i)=><tr key={r.contest}><td><a href={'#/contests/'+r.contest}>{r.title}</a></td><td>{r.rank}</td><td>{r.rating}</td><td>{i?r.rating-rows[i-1].rating:'—'}</td></tr>)}
    </tbody></table></div>
  </>
}
type ProgressLevel = {level:string; solved:number; total:number}

function PracticeProgress({levels,solved,own}:{levels:ProgressLevel[];solved:number;own:boolean}) {
  const total=levels.reduce((sum,row)=>sum+row.total,0)
  const percent=total ? solved*100/total : 0
  return <section className="card stack progress-card">
    <h2>Tiến độ luyện tập</h2>
    <div className="practice-summary">
      <div className="ring" style={{background:`conic-gradient(var(--brand) ${percent}%, var(--brand-soft) 0)`}}>
        <div><strong>{solved}<small>/{total}</small></strong>Đã giải</div>
      </div>
      <div className="level-count">{levels.map(({level,solved,total},i)=>
        <div key={level}><i className={'level'+i}/>{level}<b>{solved}<small>/{total}</small></b></div>
      )}</div>
    </div>
    {own&&<a href="#/learn" className="btn soft"><Route size={16}/>Lộ trình của tôi</a>}
  </section>
}

function Profile({parts,user}:PageProps) {
  const {data:d,error}=useApi('profile/'+encodeURIComponent(parts[1]))
  if(!d)return <div className={error?'error':'empty'}>{error||'Đang tải hồ sơ…'}</div>
  const end=Date.parse(d.today)
  const dates=Array.from({length:364},(_,i)=>new Date(end-(363-i)*86400000).toISOString().slice(0,10))
  return <div className="stack">
    <div className="page-head"><div><h1>{d.name||d.username}</h1><p>@{d.username} · {d.level||'Chưa xếp hạng'}</p></div>
      <a className="btn" href="#/rankings"><Trophy size={16}/>Xếp hạng</a></div>
    {d.bio&&<div className="prose">{d.bio}</div>}
    <div className="metrics">
      {[['Bài đã giải',d.solved],['Lượt AC',d.ac+' / '+d.total],['Đúng một phần',d.partial],['Điểm luyện tập',d.pp],['Rating',d.rating??'—']].map(([k,v])=><div key={k}>{k}<strong>{v}</strong></div>)}
    </div>
    <div className="profile-overview">
      <PracticeProgress levels={d.practice} solved={d.solved} own={user?.username===d.username}/>
      <section className="card stack">
        <div className="row between"><h2 className="row"><CalendarDays size={18}/>Hoạt động trong 52 tuần</h2><b className="row"><Flame color="#ea8437" size={18}/>{d.streak} ngày liên tiếp · Kỷ lục {d.longest_streak} ngày</b></div>
        <div className="table-wrap"><div className="heatmap">{dates.map(date=>{
          const n=d.days[date]||0
          return <span key={date} title={date+' · '+n+' lượt AC'} data-n={Math.min(4,n)}/>
        })}</div></div><div className="row between"><small>{dates[0]}</small><small>Mỗi ô là một ngày · Màu đậm hơn khi có nhiều lượt AC · UTC+7</small><small>{d.today}</small></div>
      </section>
    </div>
    <div className="split">
      <section className="card stack"><h2 className="row"><Award size={20}/>Lịch sử Rating</h2><Chart rows={d.history}/></section>
      <section className="card stack"><h2>Bài đã giải theo chủ đề</h2>
        {Object.keys(d.topics).map(k=><div key={k}><div className="row between">{k}<b>{d.topics[k]}</b></div><progress max={d.solved} value={d.topics[k]}/></div>)}
        {!d.solved&&<p className="muted">Chưa có bài đạt AC.</p>}
      </section>
    </div>
    <section className="card stack"><h2>Điểm luyện tập · {d.pp} PP</h2>
      <details><summary>Cách tính PP</summary><p>Tính tối đa 300 bài có điểm cao nhất. Trọng số mỗi vị trí bằng 98,514% vị trí trước. Mỗi bài đạt AC được cộng 0,05 điểm.</p></details>
      {!!d.breakdown.length&&<div className="table-wrap"><table><thead><tr><th>Bài tập</th><th>Điểm tốt nhất</th><th>Trọng số</th><th>Đóng góp</th></tr></thead>
        <tbody>{d.breakdown.map((p:any)=><tr key={p.code}><td><a href={'#/problem/'+p.code}>{p.title}</a></td><td>{p.points}</td><td>{p.weight.toFixed(4)}</td><td>{(p.weight*p.points).toFixed(3)}</td></tr>)}</tbody>
      </table></div>}
    </section>
  </div>
}

export default function Rankings(props:PageProps){
  const [metric,order]=useState('pp'), [q,search]=useState('')
  const profile=props.parts[0]==='profile'
  const {data:d,error}=useApi(profile?null:'rankings',30000)
  if(profile)return <Profile {...props}/>
  if(!d)return <div className={error?'error':'empty'}>{error||'Đang tải xếp hạng…'}</div>
  const rows=d.items.filter((r:any)=>r[metric]!=null).sort((a:any,b:any)=>b[metric]-a[metric])
  let rank=0
  const list=rows.map((r:any,i:number)=>{
    if(!i||rows[i-1][metric]!==r[metric])rank=i+1
    return {...r,rank}
  }).filter((r:any)=>(r.username+' '+r.name).toLowerCase().includes(q.toLowerCase()))
  return <div className="stack">
    <div className="page-head"><div><h1>Bảng xếp hạng</h1><p>Cập nhật {dateTime(d.updated)}</p></div>
      {props.user&&<a className="btn" href={'#/profile/'+props.user.username}>Thống kê của tôi</a>}</div>
    <div className="card stack">
      <div className="tabs">{[['pp','Điểm luyện tập'],['solved','Số bài giải'],['rating','Rating'],['teams','Đội thi']].map(([k,v])=>
        <button key={k} className={metric===k?'active':''} onClick={()=>order(k)}>{v}</button>)}</div>
      {metric==='teams'?d.teams.length?d.teams.map((t:any)=><section key={t.id}><h2>{t.name}</h2>
        {t.rows.map((r:any)=><p className="row between" key={r.name}>#{r.rank} · {r.name}<b>{r.points} điểm</b></p>)}
      </section>):<p className="empty">Chưa có kỳ thi đội diễn ra.</p>:<>
        <input type="search" aria-label="Tìm người dùng" placeholder="Tìm người dùng…" value={q} onChange={e=>search(e.target.value)}/>
        <div className="table-wrap"><table><thead><tr><th>Hạng</th><th>Người dùng</th><th>Đã giải</th><th>PP</th><th>Rating</th><th>Phân loại</th></tr></thead><tbody>
          {list.map((r:any)=><tr key={r.username}><td>#{r.rank}</td><td><a className="link" href={'#/profile/'+r.username}>{r.name||r.username}</a></td><td>{r.solved}</td><td>{r.pp}</td><td>{r.rating??'—'}</td><td>{r.level||'—'}</td></tr>)}
        </tbody></table></div>
        {!list.length&&<p className="empty">{metric==='rating'?'Chưa có kết quả thi tính Rating phù hợp.':'Chưa có người dùng phù hợp.'}</p>}
      </>}
    </div>
  </div>
}
