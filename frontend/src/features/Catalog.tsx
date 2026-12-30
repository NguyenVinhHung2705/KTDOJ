import { Badge as UiBadge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Progress } from '@/components/ui/progress'
import { Checkbox } from '@/components/ui/checkbox'
import {Button as UiButton} from '@/components/ui/button'
import {Input as UiInput} from '@/components/ui/input'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import {Table as UiTable} from '@/components/ui/table'
import {ask} from '@/components/Confirm'
import {useReactTable,getCoreRowModel,getPaginationRowModel} from '@tanstack/react-table'
import {FilterPanel,TopicPicker} from '@/components/Filters'
import { Pending } from '../Feedback'
import { useState, useRef, useEffect } from 'react'
import { SlidersHorizontal, Bookmark, Search, Shuffle, CheckCircle2, CircleDashed, ChevronDown, ChevronUp,
  ArrowRight, Boxes, BookOpen, Check, ChevronRight, CodeXml, Flag, History, Library, Route, SearchX, X } from 'lucide-react'
import './Catalog.css'
import { api, go, useApi, type PageProps } from '../api/client'

export const scoringLabels={subtasks:'Theo subtask',partial:'Điểm thành phần',full:'Đúng toàn bộ'}
export type CatalogItem = { code:string; title:string; points:number; topic:string; difficulty:string; scoring?:keyof typeof scoringLabels; status:string; hasSolution:boolean; total:number; ac:number; lists:string[] }
type Item=CatalogItem
const levels = ['Dễ','Trung bình','Khó']
const columns = [
  ['code','Mã bài'], ['title','Tên bài'], ['topic','Chủ đề'], ['points','Điểm'], ['rate','Tỷ lệ đúng'], ['ac','Lượt đúng'],
] as const
type SortKey = typeof columns[number][0]
type Sort={key:SortKey;descending:boolean}
type View={userId:number;q:string;topic:string;level:string;status:string;list:string;sort:Sort
  extended:boolean;min:string;max:string;ac:string;scoring:string;editorial:boolean;blind:boolean;page:number}
const numeric = (key:SortKey)=>key==='points'||key==='rate'||key==='ac'
export const normal = (s:string)=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d')
export function topicOptions(items:Pick<CatalogItem,'topic'>[]){
  const counts=new Map<string,number>()
  for(const {topic} of items)counts.set(topic,(counts.get(topic)??0)+1)
  return [...counts].sort(([a],[b])=>a.localeCompare(b,'vi')).map(([name,count])=>
    <option key={name} value={name}>{name} ({count})</option>)
}
const ratio = (p:Item)=>p.total ? p.ac/p.total : -1
export function Level({level}:{level:string}) {
  return <UiBadge variant="ghost" className={'badge level'+levels.indexOf(level)}>{level}</UiBadge>
}

export function practiceOrder(a:Item,b:Item){
  return levels.indexOf(a.difficulty)-levels.indexOf(b.difficulty)
    || Number(b.topic==='Nhập môn')-Number(a.topic==='Nhập môn')
    || a.points-b.points || b.ac-a.ac
}

function PracticeCard({items,userId,blind}:{items:Item[];userId:number;blind:boolean}){
  let last=''
  try {if(userId)last=localStorage.getItem('ktdoj:'+userId+':last-practice')||''}catch{ /* Optional browser preference. */ }
  const remaining=items.filter(p=>p.status!=='solved')
  const resume=remaining.find(p=>p.code===last)??remaining.find(p=>p.status==='tried')
  const next=resume??remaining.reduce<Item|undefined>((best,item)=>!best||practiceOrder(item,best)<0?item:best,undefined)
  if(!next)return <div className="practice-pick complete">
    <span className="pick-label"><CheckCircle2 size={17}/>Đã giải hết kho bài</span>
    <UiButton asChild variant="default"><a className="btn primary" href="#/contests">Thử sức với cuộc thi <ArrowRight size={16}/></a></UiButton>
  </div>
  return <div className="practice-pick">
    <div className="pick-art" aria-hidden="true"><CodeXml size={27}/><i><Check size={13} strokeWidth={3}/></i></div>
    <span className="pick-label">{resume?<History size={16}/>:<Flag size={16}/>}
      {resume?'Làm tiếp':remaining.length===items.length?'Bài đầu tiên':'Gợi ý tiếp theo'}</span>
    <h2>{next.title}</h2>
    <div className="pick-meta"><Level level={next.difficulty}/>{!blind&&<span>{next.topic}</span>}<span>{next.points} điểm</span></div>
    <UiButton asChild variant="default"><a className="btn primary" href={'#/problem/'+encodeURIComponent(next.code)} title={next.title} aria-label={(resume?'Tiếp tục ':'Bắt đầu ')+next.title}>
      {resume?'Tiếp tục':'Bắt đầu'}<ArrowRight size={17}/></a></UiButton>
  </div>
}

function Explore(){
  return <aside className="card catalog-explore" aria-label="Khám phá">
    <h2>Khám phá</h2>
    {([
      ['learn','Lộ trình học','Chọn bài theo mục tiêu',Route],
      ['visualize','Trực quan thuật toán','Xem từng bước chạy',Boxes],
      ['knowledge','Tài liệu học tập','Đọc tài liệu được chia sẻ',Library],
    ] as const).map(([path,title,detail,Icon])=>
      <a href={'#/'+path} key={path}><i><Icon size={19}/></i><span><b>{title}</b><small>{detail}</small></span><ChevronRight size={16}/></a>)}
  </aside>
}

export default function Catalog({user,requireLogin}:PageProps) {
  const {data,error,reload} = useApi<{items:Item[];labels:string[]}>('problems')
  const search = useRef<HTMLInputElement>(null)
  const userId=user?.id??0
  const [view]=useState<View|undefined>(()=>history.state?.catalog?.userId===userId?history.state.catalog:undefined)
  const [q,query]=useState(view?.q??''), [topic,filter]=useState(view?.topic??''), [level,difficulty]=useState(view?.level??''), [status,setStatus]=useState(view?.status??'')
  const [list,setList]=useState(()=>view?.list??(user&&new URLSearchParams(location.hash.split('?')[1]).get('saved')==='1'?'Đã lưu':'')), [err,msg]=useState('')
  const [sort,order]=useState<Sort>(view?.sort??{key:'ac',descending:true})
  function sortBy(key:SortKey) {
    order(previous=>({key,descending:previous.key===key?!previous.descending:numeric(key)}))
  }
  useEffect(()=>{
    const focus=(e:KeyboardEvent)=>{
      if(e.key!=='/'||e.ctrlKey||e.altKey||e.metaKey||e.isComposing||document.querySelector('dialog[open],[role=dialog],[role=alertdialog]'))return
      if(document.activeElement?.closest('input,textarea,select,[contenteditable]'))return
      e.preventDefault()
      search.current?.focus()
    }
    document.addEventListener('keydown',focus)
    return ()=>document.removeEventListener('keydown',focus)
  },[])
  const [extended,toggle]=useState(false), [min,setMin]=useState(view?.min??''), [max,setMax]=useState(view?.max??'')
  const [ac,setAC]=useState(view?.ac??''), [editorial,setEditorial]=useState(view?.editorial??false), [page,turn]=useState(view?.page??1)
  const [blind,hideTopic]=useState(view?.blind??false)
  const [name,rename]=useState('')
  const [saving,setSaving]=useState<string|null>(null)
  const changeList=async(action:string)=>{
    if(action==='delete'&&!await ask('Xóa danh sách “'+list+'” và các dấu lưu trong danh sách này?'))return
    const label=action==='create'?name.trim():list
    try{
      await api('collections',{action,label,name:name.trim()})
      msg('');setList(action==='delete'?'Đã lưu':name.trim());rename('');reload()
    }catch(e){msg((e as Error).message)}
  }
  // Keep private list names out of shared URLs. Only restore this history entry for its original user.
  const [scoring,setScoring]=useState(view?.scoring??'')
  const criteria=JSON.stringify([q,topic,level,status,list,sort,min,max,ac,scoring,editorial])
  const previous=useRef(criteria)
  useEffect(()=>{
    if(previous.current!==criteria){previous.current=criteria;turn(1)}
  },[criteria])
  useEffect(()=>{
    const catalog:View={userId,q,topic,level,status,list,sort,extended,min,max,ac,scoring,editorial,blind,page}
    history.replaceState({...history.state,catalog},'')
  },[userId,q,topic,level,status,list,sort,extended,min,max,ac,scoring,editorial,blind,page])
  const all=data?.items||[]
  const labels=[...new Set(['Đã lưu',...(data?.labels||[])])]
  const pool=all.filter(p=>(!topic||p.topic===topic)&&(!level||p.difficulty===level)
    &&(!scoring||p.scoring===scoring)
    &&(!min||p.points>=Number(min))&&(!max||p.points<=Number(max))
    &&(!ac||ratio(p)*100>=Number(ac))&&(!editorial||p.hasSolution)
    &&(!list||p.lists.includes(list))&&normal(p.title+' '+p.code+' '+p.topic).includes(normal(q.trim())))
  const solved=pool.filter(p=>p.status==='solved').length
  const rows=pool.filter(p=>status==='unsolved'?p.status!=='solved':!status||(p.status||'new')===status)
  rows.sort((a,b)=>{
    const key=sort.key
    const difference=key==='rate'?ratio(a)-ratio(b):key==='ac'||key==='points'?a[key]-b[key]:a[key].localeCompare(b[key],'vi',{numeric:true})
    return (sort.descending?-difference:difference)||a.code.localeCompare(b.code,'vi',{numeric:true})
  })
  const save=async (item:Item)=>{
    if(!user)return requireLogin()
    if(saving)return
    setSaving(item.code)
    const label=list||'Đã lưu'
    try {msg('');await api('problems/'+encodeURIComponent(item.code)+'/bookmark',{saved:!item.lists.includes(label),label});reload()}
    catch(e){msg((e as Error).message)}
    finally{setSaving(null)}
  }
  const pages=Math.max(1,Math.ceil(rows.length/15))
  const currentPage=Math.min(page,pages)
  const table=useReactTable({data:rows,columns:columns.map(([id])=>({id})),getRowId:p=>p.code,
    getCoreRowModel:getCoreRowModel(),getPaginationRowModel:getPaginationRowModel(),autoResetPageIndex:false,
    state:{pagination:{pageIndex:currentPage-1,pageSize:15}}})
  const reset=()=>{setMin('');setMax('');setAC('');setScoring('');setEditorial(false);query('');filter('');difficulty('');setStatus('')}
  const conditions:[string,()=>void][]=[]
  if(q.trim())conditions.push(['“'+q.trim()+'”',()=>query('')])
  if(topic)conditions.push([topic,()=>filter('')])
  if(level)conditions.push([level,()=>difficulty('')])
  if(scoring)conditions.push([scoringLabels[scoring as keyof typeof scoringLabels],()=>setScoring('')])
  if(status)conditions.push([({solved:'Đã giải',tried:'Đã thử',new:'Chưa làm',unsolved:'Chưa giải'} as Record<string,string>)[status],()=>setStatus('')])
  if(min)conditions.push(['Từ '+min+' điểm',()=>setMin('')])
  if(max)conditions.push(['Đến '+max+' điểm',()=>setMax('')])
  if(ac)conditions.push(['Tỷ lệ đúng ≥ '+ac+'%',()=>setAC('')])
  if(editorial)conditions.push(['Có lời giải',()=>setEditorial(false)])
  const filtered=conditions.length>0
  const searchTarget=rows.find(p=>normal(p.code)===normal(q.trim()))??(rows.length===1?rows[0]:null)
  const invalidRange=min&&max&&Number(min)>Number(max)
  const visibleColumns=columns.filter(([key])=>!blind||key!=='topic')
  return <div className="catalog">
    <div className="row between catalog-head">
      <div className="row"><h1>Kho bài tập</h1>{data&&<span role="status">{rows.length} bài</span>}</div>
      <UiButton variant="outline" size="default" type="button" className="btn random" aria-label="Chọn bài ngẫu nhiên" title="Chọn trong các bài đang hiển thị" disabled={!rows.length}
        onClick={()=>go('problem/'+encodeURIComponent(rows[Math.floor(Math.random()*rows.length)].code))}><Shuffle size={16}/>Ngẫu nhiên</UiButton>
    </div>
    <div className="catalog-side">
      {!!all.length&&<PracticeCard items={all} userId={userId} blind={blind}/>}
      <Explore/>
    </div>
    <div className="catalog-browser">
    <section className="catalog-filters" aria-label="Lọc bài tập">
      <div className="row filters">
        <label className="search"><Search size={18}/><UiInput ref={search} type="search" aria-keyshortcuts="/" placeholder="Tìm tên, mã bài hoặc chủ đề" aria-label="Tìm bài tập" value={q} autoComplete="off"
          onChange={e=>query(e.target.value)}
          onKeyDown={e=>{if(e.key==='Enter'&&!e.nativeEvent.isComposing&&q.trim()&&searchTarget)go('problem/'+encodeURIComponent(searchTarget.code))}}/>
          {!q&&<kbd aria-hidden="true">/</kbd>}</label>
        <UiNativeSelect inline aria-label="Độ khó" value={level} onChange={e=>difficulty(e.target.value)}><option value="">Độ khó</option>{levels.map(l=><option key={l}>{l}</option>)}</UiNativeSelect>
        <TopicPicker options={topicOptions(all)} value={topic} onChange={filter}/>
        {user&&<UiNativeSelect inline aria-label="Trạng thái" value={status} onChange={e=>setStatus(e.target.value)}><option value="">Trạng thái</option><option value="unsolved">Chưa giải</option><option value="solved">Đã giải</option><option value="tried">Đã thử</option><option value="new">Chưa làm</option></UiNativeSelect>}
        <FilterPanel open={extended} toggle={toggle} trigger={<UiButton variant="outline" size="default" className="btn" aria-label="Bộ lọc nâng cao" title="Bộ lọc nâng cao" aria-expanded={extended}><SlidersHorizontal size={16}/><span>Bộ lọc</span></UiButton>}><div className="row extra-filters" role="group" aria-label="Điều kiện nâng cao">
        <UiNativeSelect inline aria-label="Cách chấm điểm" value={scoring} onChange={e=>setScoring(e.target.value)}>
          <option value="">Mọi cách chấm</option>
          {Object.entries(scoringLabels).map(([id,label])=><option key={id} value={id}>{label}</option>)}
        </UiNativeSelect>
        <label>Từ điểm<UiInput type="number" min="0" aria-invalid={!!invalidRange} aria-describedby={invalidRange?'point-range-error':undefined} value={min} onChange={e=>setMin(e.target.value)}/></label>
        <label>Đến điểm<UiInput type="number" min="0" aria-invalid={!!invalidRange} aria-describedby={invalidRange?'point-range-error':undefined} value={max} onChange={e=>setMax(e.target.value)}/></label>
        <label>Tỷ lệ đúng tối thiểu (%)<UiInput type="number" min="0" max="100" value={ac} onChange={e=>setAC(e.target.value)}/></label>
        <label><Checkbox checked={editorial} onCheckedChange={checked=>setEditorial(checked===true)}/> Có lời giải</label>
        <label><Checkbox checked={blind} onCheckedChange={checked=>{hideTopic(checked===true);if(sort.key==='topic')order({key:'ac',descending:true})}}/> Ẩn cột chủ đề</label>
      </div></FilterPanel>
      </div>
      {filtered&&<div className="row filter-summary">
        {conditions.map(([label,remove],i)=><UiButton variant="ghost" size="fit" className="filter-chip" key={i} aria-label={'Bỏ lọc '+label} onClick={remove}><span>{label}</span><X size={13}/></UiButton>)}
        <UiButton variant="link" size="default" className="link" onClick={reset}>Xóa bộ lọc</UiButton>
      </div>}
      {invalidRange&&<small id="point-range-error" role="alert">Điểm bắt đầu phải nhỏ hơn hoặc bằng điểm kết thúc.</small>}
    </section>
    <Tabs className="card flush view-tabs" value={list?'saved':'all'} activationMode="manual"
      onValueChange={value=>value==='all'?setList(''):user?setList('Đã lưu'):requireLogin()}>
      <div className="collection">
        <div className="row between">
          <TabsList variant="line" aria-label="Kho bài tập">
            <TabsTrigger value="all">Tất cả bài tập</TabsTrigger>
            <TabsTrigger value="saved"><Bookmark size={16}/> Đã lưu</TabsTrigger>
          </TabsList>
          {user&&data&&<div className="practice-progress">
            <Progress aria-label="Tiến độ luyện tập" value={solved} max={pool.length||1}/>
            <span>{solved}/{pool.length} đã giải</span>
            <UiButton variant="link" size="default" className="link" aria-pressed={status==='unsolved'} onClick={()=>setStatus(status==='unsolved'?'':'unsolved')}>
              {status==='unsolved'?'Bỏ lọc chưa giải':(pool.length-solved)+' bài chưa giải'}</UiButton>
          </div>}
        </div>
      </div>
      <TabsContent value={list?'saved':'all'}>
        <div className="collection collection-options">
          {list&&<div className="row lists">
            {labels.length>1&&<UiNativeSelect inline aria-label="Danh sách" value={list} onChange={e=>setList(e.target.value)}>{labels.map(l=><option key={l}>{l}</option>)}</UiNativeSelect>}
            <UiInput aria-label="Tên danh sách" placeholder="Tên danh sách" value={name} maxLength={60} onChange={e=>rename(e.target.value)}/>
            <UiButton variant="outline" size="default" className="btn" disabled={!name.trim()} onClick={()=>changeList('create')}>Tạo danh sách</UiButton>
            {list!=='Đã lưu'&&<>
              <UiButton variant="outline" size="default" className="btn" disabled={!name.trim()} onClick={()=>changeList('rename')}>Đổi tên</UiButton>
              <UiButton variant="outline" size="default" className="btn danger" onClick={()=>changeList('delete')}>Xóa danh sách</UiButton></>}
          </div>}
          <div className="catalog-sort">
            <UiNativeSelect inline aria-label="Sắp xếp theo" value={sort.key} onChange={e=>sortBy(e.target.value as SortKey)}>
              {visibleColumns.map(([k,label])=><option key={k} value={k}>{label}</option>)}
            </UiNativeSelect>
            <UiButton variant="outline" size="default" className="btn" onClick={()=>sortBy(sort.key)}>{sort.descending?<ChevronDown size={15}/>:<ChevronUp size={15}/>}{sort.descending?'Giảm dần':'Tăng dần'}</UiButton>
          </div>
          {error&&<Pending error={error} retry={reload}/>}
          {err&&<div className="error" role="alert">{err}</div>}
        </div>
        <div className="table-wrap catalog-scroll" role="region" aria-label="Danh sách bài tập" tabIndex={0}>
          <UiTable embedded className={blind?'catalog-grid hide-topic':'catalog-grid'}><thead><tr>
            {columns.map(([key,label])=><th key={key} scope="col"
              aria-sort={sort.key===key?(sort.descending?'descending':'ascending'):undefined}
              title={key==='ac'?'Số lượt nộp đạt AC':key==='rate'?'Tỷ lệ lượt nộp đạt AC':'Sắp xếp theo '+label}>
              <UiButton variant="ghost" size="fit" onClick={()=>sortBy(key)}>{label}{sort.key===key&&(sort.descending?<ChevronDown size={13}/>:<ChevronUp size={13}/>)}</UiButton>
            </th>)}</tr></thead><tbody>{table.getRowModel().rows.map(({original:p})=>{
            const href='#/problem/'+encodeURIComponent(p.code)
            const saved=p.lists.includes(list||'Đã lưu')
            return <tr key={p.code}>
              <td><a href={href} aria-label={'Mã bài '+p.code}>{p.code}</a></td>
              <td><div className="catalog-title">
                <a className="problem-name" href={href}>{p.title}</a>
                {p.status==='solved'?<span className="catalog-check" title="Bạn đã giải"><CheckCircle2 size={14}/><span className="visually-hidden">Đã giải</span></span>:
                  p.status==='tried'&&<span title="Bạn đã thử"><CircleDashed size={14}/><span className="visually-hidden">Đã thử</span></span>}
                <Level level={p.difficulty}/>
                <UiButton variant="option" size="fit" className={'catalog-save'+(saved?' saved':'')} disabled={saving!==null} title={saved?'Bỏ lưu':'Lưu bài'} aria-pressed={saved} aria-label={(saved?'Bỏ lưu ':'Lưu ')+p.title} onClick={()=>save(p)}>
                  <Bookmark size={16} fill={saved?'currentColor':'none'}/></UiButton>
              </div></td>
              <td>{blind?'—':p.topic}</td><td>{p.points}<span className="mobile-unit"> điểm</span></td>
              <td><span className="mobile-unit">{p.total?'Đúng ':''}</span>{p.total?<span className="ac-rate" title={p.ac+' / '+p.total+' lượt nộp đạt AC'}>
                {(100*ratio(p)).toFixed(1)}%
                <span aria-hidden="true"><i style={{width:100*ratio(p)+'%'}}/></span>
              </span>:<span title="Chưa có bài nộp"><span className="mobile-unit">Chưa có bài nộp</span><span className="desktop-unit">—</span></span>}</td>
              <td>{p.ac}<span className="mobile-unit"> lượt đúng</span></td>
            </tr>
          })}</tbody></UiTable>
        </div>
        {pages>1&&<div className="row between pager">
          <UiButton variant="outline" size="default" className="btn" disabled={currentPage===1} onClick={()=>{turn(currentPage-1);window.scrollTo(0,0)}}>Trang trước</UiButton>
          <small role="status">Trang {currentPage} / {pages}</small>
          <UiButton variant="outline" size="default" className="btn" disabled={currentPage===pages} onClick={()=>{turn(currentPage+1);window.scrollTo(0,0)}}>Trang sau</UiButton>
        </div>}
        {!data&&!error&&<Pending label="Đang tải kho bài…"/>}
        {data&&!rows.length&&!error&&<div className="empty catalog-empty" role="status">
          {filtered?<><SearchX/><b>Không tìm thấy bài phù hợp</b>
            <span>{invalidRange?'Kiểm tra lại khoảng điểm.':'Thử bỏ bớt điều kiện hoặc tìm bằng mã bài.'}</span>
            <UiButton variant="outline" size="default" className="btn" onClick={()=>{reset();search.current?.focus()}}>Tìm lại từ đầu</UiButton></>:list?<><Bookmark/>
            <b>Danh sách này chưa có bài</b><span>Chọn biểu tượng đánh dấu bên cạnh tên bài để lưu.</span>
            <UiButton variant="outline" size="default" className="btn" onClick={()=>setList('')}>Xem kho bài tập</UiButton></>:<><BookOpen/>Kho bài đang được cập nhật.</>}
        </div>}
      </TabsContent>
    </Tabs>
    </div>
  </div>
}
