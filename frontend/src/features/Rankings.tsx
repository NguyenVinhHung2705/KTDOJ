import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {Button as UiButton} from '@/components/ui/button'
import {Input as UiInput} from '@/components/ui/input'
import {Table as UiTable} from '@/components/ui/table'
import { Pending } from '../Feedback'
import { useState } from 'react'
import { useApi, dateTime, type PageProps } from '../api/client'
import { Search } from 'lucide-react'
import './Rankings.css'

const normalize=(s:string)=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d')
const pp=new Intl.NumberFormat('vi-VN',{maximumFractionDigits:3})

export default function Rankings(props:PageProps){
  const [metric,order]=useState('pp'), [q,search]=useState('')
  const {data:d,error,reload}=useApi('rankings',30000)
  if(!d)return <Pending error={error} retry={reload} label="Đang tải xếp hạng…"/>
  const rows=d.items.filter((r:any)=>r[metric]!=null).sort((a:any,b:any)=>b[metric]-a[metric])
  let rank=0
  const ranked=rows.map((r:any,i:number)=>{
    if(!i||rows[i-1][metric]!==r[metric])rank=i+1
    return {...r,rank}
  })
  const term=normalize(q.trim())
  const list=ranked.filter((r:any)=>normalize(r.username+' '+(r.name||'')).includes(term))
  const mine=ranked.find((r:any)=>r.username===props.user?.username)
  return <div className="stack rankings">
    <div className="page-head"><div><h1>Bảng xếp hạng</h1><p>Cập nhật {dateTime(d.updated)}</p></div>
      <div className="row"><UiButton asChild variant="outline"><a className="btn" href="#/users">Tìm người dùng</a></UiButton>
        {props.user&&<UiButton asChild variant="outline"><a className="btn" href={'#/profile/'+props.user.username}>Thống kê của tôi</a></UiButton>}</div></div>
    <Tabs className="card flush view-tabs" value={metric} onValueChange={order}>
      <TabsList variant="line" aria-label="Xếp hạng theo">
        {[['pp','Điểm luyện tập'],['solved','Số bài giải'],['rating','Rating'],['teams','Đội thi']].map(([key,label])=>
          <TabsTrigger key={key} value={key}>{label}</TabsTrigger>)}
      </TabsList>
      <TabsContent value={metric}>
        {metric==='teams'?d.teams.length?d.teams.map((t:any)=><section className="inner" key={t.id}><h2>{t.name}</h2>
          {t.rows.map((r:any)=><p className="row between" key={r.name}>#{r.rank} · {r.name}<b>{r.points} điểm</b></p>)}
        </section>):<p className="empty">Chưa có kỳ thi đội diễn ra.</p>:<>
          <div className="row between inner">
            <label className="search"><Search size={17}/><UiInput type="search" aria-label="Tìm người dùng" placeholder="Tên đăng nhập hoặc họ tên…" value={q} onChange={e=>search(e.target.value)}/></label>
            <small role="status">{list.length} người dùng{mine&&' · Hạng của bạn #'+mine.rank}</small>
          </div>
          <div className="table-wrap"><UiTable embedded aria-label="Thứ hạng luyện tập"><thead><tr><th>Hạng</th><th>Người dùng</th><th>Đã giải</th><th title="Điểm luyện tập">PP</th><th>Rating</th><th>Phân loại</th></tr></thead><tbody>
            {list.map((r:any)=><tr key={r.username} className={r===mine?'rank-mine':''}>
              <td><span className={'rank-number rank-'+r.rank}>#{r.rank}</span></td>
              <td><a className="link" href={'#/profile/'+encodeURIComponent(r.username)}>{r.name||r.username}</a>
                {r.name&&r.name!==r.username&&<small>@{r.username}</small>}</td>
              <td className={metric==='solved'?'rank-active':''}><span>Đã giải </span>{r.solved}</td>
              <td className={metric==='pp'?'rank-active':''}><span>PP </span>{r.pp==null?'—':pp.format(r.pp)}</td>
              <td className={metric==='rating'?'rank-active':''}><span>Rating </span>{r.rating??'—'}</td>
              <td>{r.level||<span className="rank-none">—</span>}</td>
            </tr>)}
          </tbody></UiTable></div>
          {!list.length&&<p className="empty" role="status">{metric==='rating'?'Chưa có kết quả thi tính Rating phù hợp.':'Chưa có người dùng phù hợp.'}
            {term&&<> <UiButton variant="link" size="default" className="link" onClick={()=>search('')}>Xóa tìm kiếm</UiButton></>}</p>}
        </>}
      </TabsContent>
    </Tabs>
  </div>
}
