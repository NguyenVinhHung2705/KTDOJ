import {Button as UiButton} from '@/components/ui/button'
import {Input as UiInput} from '@/components/ui/input'
import {Table as UiTable} from '@/components/ui/table'
import { Pending } from '../Feedback'
import { useEffect, useState } from 'react'
import { ArrowDown, ChevronLeft, ChevronRight, Search, UsersRound } from 'lucide-react'
import { useApi, type PageProps } from '../api/client'
import { Avatar } from './Avatar'
import './Users.css'

type Metric = 'rating' | 'pp' | 'solved'
type Member = {
  rank:number; username:string; name:string; avatar_url:string|null
  rating:number|null; level:string|null; pp:number; solved:number
}
type Board = { items:Member[]; total:number; page:number; pages:number; page_size:number; sort:Metric }

const points = new Intl.NumberFormat('vi-VN', {minimumFractionDigits:2,maximumFractionDigits:3})
const number = (value:number)=>value.toLocaleString('vi-VN')

function url(metric:Metric, term:string, page=1) {
  const params=new URLSearchParams()
  if(metric!=='rating')params.set('sort',metric)
  if(term)params.set('q',term)
  if(page>1)params.set('page',String(page))
  return 'users'+(params.size?'?'+params:'')
}

function Pager({data,term}:{data:Board;term:string}) {
  const {page,pages,total,page_size,items,sort}=data
  const indices=Array.from(new Set([1,page-1,page,page+1,pages])).filter(n=>n>=1&&n<=pages).sort((a,b)=>a-b)
  const link=(n:number)=>'#/'+url(sort,term,n)
  const start=(page-1)*page_size
  return <div className="users-pages">
    {pages>1&&<nav aria-label="Phân trang người dùng">
      <a href={page>1?link(page-1):undefined} aria-disabled={page===1} aria-label="Trang trước"><ChevronLeft size={15}/></a>
      {indices.map((n,i)=><span key={n}>
        {n-indices[i-1]>1&&<span aria-hidden="true">…</span>}
        <a href={link(n)} aria-current={n===page?'page':undefined} aria-label={'Trang '+n}>{n}</a>
      </span>)}
      <a href={page<pages?link(page+1):undefined} aria-disabled={page===pages} aria-label="Trang sau"><ChevronRight size={15}/></a>
    </nav>}
    <span role="status">{pages>1&&number(start+1)+'–'+number(start+items.length)+' / '}{number(total)} người dùng</span>
  </div>
}

function MemberRow({row,own}:{row:Member;own:boolean}) {
  const {rating,level,username,name}=row
  return <tr data-level={level??''} className={own?'users-me':''}>
    <td><span className="users-rank">{number(row.rank)}</span></td>
    <td><span className="users-key">Rating </span><span className="users-rating" title={level||'Chưa có rating'}>
      <i aria-hidden="true"/>{rating??'—'}
    </span></td>
    <td className="users-person">
      <a href={'#/profile/'+encodeURIComponent(username)}>
        <Avatar compact name={username} url={row.avatar_url}/>
        <span><b>{username}</b>{name&&name!==username&&<small>{name}</small>}</span>
      </a>
    </td>
    <td><span className="users-key">PP </span>{points.format(row.pp)}</td>
    <td><span className="users-key">Đã giải </span>{number(row.solved)}</td>
  </tr>
}

export default function UsersPage({user}:PageProps) {
  const params=new URLSearchParams(location.hash.split('?')[1])
  const sort=params.get('sort')
  const metric:Metric=sort==='pp'||sort==='solved'?sort:'rating'
  const initial=params.get('q')?.slice(0,150).trim()||''
  const [input,setInput]=useState(initial)
  const [term,setTerm]=useState(initial)
  useEffect(()=>{
    const timer=setTimeout(()=>setTerm(input.trim()),300)
    return ()=>clearTimeout(timer)
  },[input])
  const page=term===initial?Number(params.get('page'))||1:1
  const {data,error,reload}=useApi<Board>(url(metric,term,page),60000)
  function column(key:Metric,label:string) {
    return <th scope="col" aria-sort={metric===key?'descending':undefined}>
      <a href={'#/'+url(key,term)} title={'Xếp hạng theo '+label.toLowerCase()}>
        {label}{metric===key&&<ArrowDown size={13} aria-hidden="true"/>}
      </a>
    </th>
  }
  return <section className="users-board" aria-labelledby="users-title">
    <header>
      <h1 id="users-title">Người dùng</h1>
      <UiButton asChild variant="outline"><a className="btn" href="#/rankings"><UsersRound size={17}/>Bảng xếp hạng</a></UiButton>
    </header>
    <div className="users-tools">
      {data?<Pager data={data} term={term}/>:<span role="status">{error?'':'Đang tải…'}</span>}
      <form role="search" onSubmit={event=>{
        event.preventDefault()
        const target='#/'+url(metric,input.trim())
        if(location.hash===target)reload()
        else location.hash=target
      }}>
        <UiButton variant="ghost" size="icon-sm" aria-label="Tìm kiếm"><Search size={16}/></UiButton>
        <UiInput type="search" aria-label="Tìm người dùng" placeholder="Tìm tên đăng nhập hoặc họ tên…" autoComplete="off"
          maxLength={150} value={input} onChange={event=>setInput(event.target.value)}/>
      </form>
    </div>
    {error?<Pending error={error} retry={reload}/>:
      <div className="users-table">
        <UiTable embedded data-sort={metric} aria-label="Bảng xếp hạng người dùng" aria-busy={!data}>
          <thead><tr>
            <th scope="col">Hạng</th>
            {column('rating','Rating')}
            <th scope="col">Tên người dùng</th>
            {column('pp','Điểm PP')}
            {column('solved','Đã giải')}
          </tr></thead>
          <tbody>
            {data?.items.map(row=><MemberRow key={row.username} row={row} own={row.username===user?.username}/>)}
            {data&&!data.total&&<tr><td colSpan={5} className="users-empty">
              {term?'Không tìm thấy người dùng phù hợp.':'Chưa có người dùng.'}
              {term&&<UiButton variant="link" size="default" className="link" onClick={()=>{setInput('');setTerm('')}}>Xóa tìm kiếm</UiButton>}
            </td></tr>}
          </tbody>
        </UiTable>
      </div>}
    {data&&data.total>0&&<footer>
      <span>{metric==='rating'?'Người chưa có rating được xếp sau theo điểm luyện tập (PP).':
        metric==='pp'?'PP là điểm luyện tập trên các bài công khai.':'Mỗi bài luyện tập đạt AC được tính một lần.'}</span>
      {data.pages>1&&<Pager data={data} term={term}/>}
    </footer>}
  </section>
}
