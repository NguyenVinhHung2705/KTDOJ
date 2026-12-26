import { useState, useRef, useEffect } from 'react'
import { SlidersHorizontal, Bookmark, Search, Shuffle, CheckCircle2, CircleDashed, ChevronDown, ChevronUp } from 'lucide-react'
import './Catalog.css'
import { api, go, useApi, type PageProps } from '../api/client'

type Item = { code:string; title:string; points:number; topic:string; difficulty:string; status:string; hasSolution:boolean; total:number; ac:number; lists:string[] }
const levels = ['Dễ','Trung bình','Khó']
const columns = [
  ['code','Mã bài'], ['title','Tên bài'], ['topic','Chủ đề'], ['points','Điểm'], ['rate','% AC'], ['ac','# AC'],
] as const
type SortKey = typeof columns[number][0]
const numeric = (key:SortKey)=>key==='points'||key==='rate'||key==='ac'
const normal = (s:string)=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d')
const ratio = (p:Item)=>p.total ? p.ac/p.total : -1
export function Level({level}:{level:string}) {
  return <span className={'badge level'+levels.indexOf(level)}>{level}</span>
}

export default function Catalog({user,requireLogin}:PageProps) {
  const {data,error,reload} = useApi<{items:Item[];labels:string[]}>('problems')
  const search = useRef<HTMLInputElement>(null)
  const [q,query]=useState(''), [topic,filter]=useState(''), [level,difficulty]=useState(''), [status,setStatus]=useState('')
  const [list,setList]=useState(''), [err,msg]=useState('')
  const [sort,order]=useState<{key:SortKey;descending:boolean}>({key:'ac',descending:true})
  function sortBy(key:SortKey) {
    order(previous=>({key,descending:previous.key===key?!previous.descending:numeric(key)}))
  }
  useEffect(()=>{
    const focus=(e:KeyboardEvent)=>{if(e.key==='/'&&!document.querySelector('dialog[open]')&&document.activeElement!==search.current){e.preventDefault(); search.current?.focus()}}
    document.addEventListener('keydown',focus)
    return ()=>document.removeEventListener('keydown',focus)
  },[])
  const [extended,toggle]=useState(false), [min,setMin]=useState(''), [max,setMax]=useState('')
  const [ac,setAC]=useState(''), [editorial,setEditorial]=useState(false), [page,turn]=useState(1)
  const [name,rename]=useState('')
  const changeList=async(action:string)=>{
    if(action==='delete'&&!window.confirm('Xóa danh sách “'+list+'” và các dấu lưu trong danh sách này?'))return
    const label=action==='create'?name.trim():list
    try{
      await api('collections',{action,label,name:name.trim()})
      msg('');setList(action==='delete'?'Đã lưu':name.trim());rename('');reload()
    }catch(e){msg((e as Error).message)}
  }
  useEffect(()=>turn(1),[q,topic,level,status,list,sort,min,max,ac,editorial])
  const all=data?.items||[]
  const topics=[...new Set(all.map(p=>p.topic))]
  const labels=[...new Set(['Đã lưu',...(data?.labels||[])])]
  const rows=all.filter(p=>(!topic||p.topic===topic)&&(!level||p.difficulty===level)&&(!status||(p.status||'new')===status)
    &&(!min||p.points>=Number(min))&&(!max||p.points<=Number(max))
    &&(!ac||ratio(p)*100>=Number(ac))&&(!editorial||p.hasSolution)
    &&(!list||p.lists.includes(list))&&normal(p.title+' '+p.code+' '+p.topic).includes(normal(q.trim())))
  rows.sort((a,b)=>{
    const key=sort.key
    const difference=key==='rate'?ratio(a)-ratio(b):key==='ac'||key==='points'?a[key]-b[key]:a[key].localeCompare(b[key],'vi',{numeric:true})
    return (sort.descending?-difference:difference)||a.code.localeCompare(b.code,'vi',{numeric:true})
  })
  const save=async (item:Item)=>{
    if(!user)return requireLogin()
    const label=list||'Đã lưu'
    try {msg('');await api('problems/'+item.code+'/bookmark',{saved:!item.lists.includes(label),label});reload()}
    catch(e){msg((e as Error).message)}
  }
  const pages=Math.max(1,Math.ceil(rows.length/15))
  const currentPage=Math.min(page,pages)
  const reset=()=>{setMin('');setMax('');setAC('');setEditorial(false);query('');filter('');difficulty('');setStatus('');setList('')}
  return <div className="stack catalog">
    <h1 className="visually-hidden">Kho bài tập</h1>
    <section className="catalog-filters" aria-label="Lọc bài tập">
      <div className="row filters">
        <label className="search"><Search size={18}/><input ref={search} type="search" placeholder="Tìm tên hoặc mã bài…" aria-label="Tìm bài tập" value={q} onChange={e=>query(e.target.value)}/><kbd>/</kbd></label>
        <select aria-label="Độ khó" value={level} onChange={e=>difficulty(e.target.value)}><option value="">Độ khó</option>{levels.map(l=><option key={l}>{l}</option>)}</select>
        <select aria-label="Chủ đề" className="topic-filter" value={topic} onChange={e=>filter(e.target.value)}><option value="">Chủ đề</option>{topics.map(t=><option key={t}>{t}</option>)}</select>
        {user&&<select aria-label="Trạng thái" value={status} onChange={e=>setStatus(e.target.value)}><option value="">Trạng thái</option><option value="solved">Đã giải</option><option value="tried">Đã thử</option><option value="new">Chưa làm</option></select>}
        <button className="btn primary" aria-label="Bộ lọc nâng cao" aria-expanded={extended} onClick={()=>toggle(!extended)}><SlidersHorizontal size={16}/><span>Nâng cao</span></button>
        <button type="button" className="btn random" title="Chọn bài ngẫu nhiên" aria-label="Chọn bài ngẫu nhiên" disabled={!rows.length}
          onClick={()=>go('problem/'+rows[Math.floor(Math.random()*rows.length)].code)}><Shuffle size={16}/><span>Ngẫu nhiên</span></button>
        {list&&labels.length>1&&<select aria-label="Danh sách" value={list} onChange={e=>setList(e.target.value)}>{labels.map(l=><option key={l}>{l}</option>)}</select>}
      </div>
      {extended&&<div className="row extra-filters">
        <label>Từ điểm<input type="number" min="0" value={min} onChange={e=>setMin(e.target.value)}/></label>
        <label>Đến điểm<input type="number" min="0" value={max} onChange={e=>setMax(e.target.value)}/></label>
        <label>AC tối thiểu (%)<input type="number" min="0" max="100" value={ac} onChange={e=>setAC(e.target.value)}/></label>
        <label><input type="checkbox" checked={editorial} onChange={e=>setEditorial(e.target.checked)}/> Có lời giải</label>
        <button className="link" onClick={reset}>Đặt lại</button>
      </div>}
    </section>
    <section className="card flush">
      <div className="collection">
        <div className="row between"><div className="tabs">
          <button className={!list?'active':''} onClick={()=>setList('')}>Tất cả bài tập</button>
          <button className={list?'active':''} onClick={()=>user?setList('Đã lưu'):requireLogin()}><Bookmark size={16}/> Đã lưu</button>
        </div></div>
        {list&&<div className="row lists">
          <input placeholder="Tên danh sách" value={name} maxLength={60} onChange={e=>rename(e.target.value)}/>
          <button className="btn" disabled={!name.trim()} onClick={()=>changeList('create')}>Tạo danh sách</button>
          {list!=='Đã lưu'&&<>
            <button className="btn" disabled={!name.trim()} onClick={()=>changeList('rename')}>Đổi tên</button>
            <button className="btn danger" onClick={()=>changeList('delete')}>Xóa danh sách</button></>}
        </div>}
        {(topic||rows.length!==all.length)&&<div className="row muted">{topic&&<span className="badge">{topic}</span>}{rows.length} kết quả<button className="link" onClick={reset}>Xóa bộ lọc</button></div>}
        {(error||err)&&<div className="error">{error||err} <button className="link" onClick={reload}>Thử lại</button></div>}
      </div>
      <div className="table-wrap catalog-scroll" role="region" aria-label="Danh sách bài tập" tabIndex={0}>
        <table className="catalog-grid"><thead><tr>
          {columns.map(([key,label])=><th key={key} scope="col" role="button" tabIndex={0}
            aria-sort={sort.key===key?(sort.descending?'descending':'ascending'):undefined}
            title={key==='ac'?'Số lượt nộp đạt AC':key==='rate'?'Tỷ lệ lượt nộp đạt AC':'Sắp xếp theo '+label}
            onClick={()=>sortBy(key)}
            onKeyDown={event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();sortBy(key)}}}>
            <span>{label}{sort.key===key&&(sort.descending?<ChevronDown size={13}/>:<ChevronUp size={13}/>)}</span>
          </th>)}</tr></thead><tbody>{rows.slice((currentPage-1)*15,currentPage*15).map(p=>{
          const href='#/problem/'+p.code
          const saved=p.lists.includes(list||'Đã lưu')
          return <tr key={p.code}>
            <td><a href={href}>{p.code}</a></td>
            <td><div className="catalog-title">
              <a className="problem-name" href={href}>{p.title}</a>
              {p.status==='solved'?<span className="catalog-check" title="Bạn đã giải"><CheckCircle2 size={14}/><span className="visually-hidden">Đã giải</span></span>:
                p.status==='tried'&&<span title="Bạn đã thử"><CircleDashed size={14}/><span className="visually-hidden">Đã thử</span></span>}
              <button className={'catalog-save'+(saved?' saved':'')} aria-pressed={saved} aria-label={(saved?'Bỏ lưu ':'Lưu ')+p.title} onClick={()=>save(p)}>
                <Bookmark size={14} fill={saved?'currentColor':'none'}/></button>
            </div></td>
            <td>{p.topic}</td><td>{p.points}</td>
            <td>{p.total?(100*ratio(p)).toFixed(1)+'%':<span title="Chưa có bài nộp">—</span>}</td>
            <td>{p.ac}</td>
          </tr>
        })}</tbody></table>
      </div>
      {pages>1&&<div className="row between pager">
        <button className="btn" disabled={currentPage===1} onClick={()=>{turn(currentPage-1);window.scrollTo(0,0)}}>Trang trước</button>
        <small>{currentPage} / {pages}</small>
        <button className="btn" disabled={currentPage===pages} onClick={()=>{turn(currentPage+1);window.scrollTo(0,0)}}>Trang sau</button>
      </div>}
      {!rows.length&&<div className="empty">{data?'Chưa có bài tập phù hợp.':'Đang tải kho bài…'}</div>}
    </section>
  </div>
}
