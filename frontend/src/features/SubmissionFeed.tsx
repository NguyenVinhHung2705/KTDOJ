import { Progress } from '@/components/ui/progress'
import {Button as UiButton} from '@/components/ui/button'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import {Input as UiInput} from '@/components/ui/input'
import {MobileFilters} from '@/components/Filters'
import { Pending } from '../Feedback'
import { useState, type FormEvent } from 'react'
import {
  ChartNoAxesColumn, ChevronLeft, ChevronRight, Clock3, Cpu, List, LoaderCircle,
  Pause, Play, RefreshCw, SlidersHorizontal, UserRound,
} from 'lucide-react'
import { go, useApi, type PageProps } from '../api/client'
import { names } from './Result'
import { languageName } from './languages'
import './SubmissionFeed.css'

type Score = { points:number|null; maximum:number }
type Progress = { state:string; completed:number|null; total:number|null }
type Item = Score & {
  id:number; user:string; code:string; title:string; entry:number|null; created:string
  language:string; state:string; verdict:string; seconds:number|null; memory:number|null
  progress:Progress|null; rejudging:boolean
  exam:null | (Score & { contest:number; virtual:boolean; title:string })
}
type Stats = { total:number; accepted:number; partial:number; pending:number }
type Feed = {
  items:Item[]; now:string; page:number; pages:number; page_size:number; stats:Stats
  languages:Record<string,string>
}

export function score(s:Score & {exam?:Score|null}) {
  const result=s.exam??s
  return result.points==null?'—':result.points+' / '+result.maximum
}
export { languageName }
export const memorySize=(kib:number|null)=>kib==null?'—':kib<1024?kib+' KiB':(kib/1024).toFixed(2)+' MiB'
const count=(n:number)=>n.toLocaleString('vi-VN')
const timestamp=new Intl.DateTimeFormat('vi-VN',{dateStyle:'short',timeStyle:'medium',timeZone:'Asia/Ho_Chi_Minh'})
const relative=new Intl.RelativeTimeFormat('vi-VN')

function SubmittedAt({created,now}:{created:string;now:string}) {
  const date=new Date(created)
  const age=Math.max(0,Math.floor((Date.parse(now)-date.getTime())/1000))
  const full=timestamp.format(date)
  return <time dateTime={created} title={full+' (GMT+7)'}>
    {age<5?'Vừa xong':age<60?relative.format(-age,'second'):age<3600?relative.format(-Math.floor(age/60),'minute'):full}
  </time>
}

export function GradingProgress({progress,rejudging}:{progress:Progress;rejudging:boolean}) {
  const {state,completed,total}=progress
  const showCount=state==='G'&&total!=null&&total>0&&completed!=null
  return <div className="sb-progress" role="status">
    <span>{rejudging?'Chấm lại · ':''}{names[state]}{showCount&&' · '+completed+'/'+total+' test'}</span>
    {showCount&&<Progress aria-label="Tiến độ chấm" max={total} value={completed}/>}
  </div>
}

function SubmissionRow({item:s,now,filters}:{item:Item;now:string;filters:string}) {
  const verdict=s.verdict||s.state
  const detail='#/submission/'+s.id+(filters?'?'+filters:'')
  const points=(s.exam??s).points
  const tone=!s.verdict?'pending':verdict==='AC'?'accepted':verdict==='PAC'||(points??0)>0?'partial':'failed'
  return <li className="sb-row">
    <a href={detail} className={'sb-score sb-'+tone} title={names[verdict]}
      aria-label={'Xem bài nộp #'+s.id+' · '+names[verdict]+' · '+score(s)}>
      {!s.verdict?<LoaderCircle size={18} className="sb-spinner"/>:<strong>{score(s)}</strong>}
      <span>{verdict} <i/> {languageName(s.language)}</span>
    </a>
    <div className="sb-main">
      <a className="sb-task" href={'#/problem/'+encodeURIComponent(s.code)+(s.entry?'/'+s.entry:'')}>{s.title}</a>
      <div className="sb-meta">
        <a className="sb-user" href={'#/profile/'+encodeURIComponent(s.user)}>{s.user}</a>
        <SubmittedAt created={s.created} now={now}/>
        <a className="sb-id" href={detail}>#{s.id}</a>
        {s.exam&&<a className="sb-contest" href={'#/contests/'+s.exam.contest+(s.exam.virtual?'/virtual':'')}>
          {s.exam.virtual?'Thi ảo':'Thi'} · {s.exam.title}</a>}
      </div>
    </div>
    {s.progress&&<GradingProgress progress={s.progress} rejudging={s.rejudging}/>}
    <a className="sb-usage" href={detail} aria-label={'Chi tiết #'+s.id}>
      <span title="Thời gian chạy"><Clock3 size={13}/>{s.seconds==null?'—':s.seconds.toFixed(3)+' s'}</span>
      <span title="Bộ nhớ"><Cpu size={13}/>{memorySize(s.memory)}</span>
    </a>
  </li>
}

function Pager({data,link}:{data:Feed;link:(page:number)=>string}) {
  const {page,pages,page_size,stats}=data
  const indices=Array.from(new Set([1,page-1,page,page+1,pages])).filter(n=>n>=1&&n<=pages).sort((a,b)=>a-b)
  return <div className="sb-pager">
    <small>{stats.total?count((page-1)*page_size+1)+'–'+count((page-1)*page_size+data.items.length)+' / ':''}
      {count(stats.total)} bài nộp</small>
    {pages>1&&<nav aria-label="Phân trang bài nộp">
      {page>1&&<a aria-label="Trang trước" href={link(page-1)}><ChevronLeft size={16}/></a>}
      {indices.map((n,i)=><span key={n}>
        {i>0&&n-indices[i-1]>1&&<span aria-hidden="true">…</span>}
        <a aria-label={'Trang '+n} aria-current={page===n?'page':undefined} href={link(n)}>{n}</a>
      </span>)}
      {page<pages&&<a aria-label="Trang sau" href={link(page+1)}><ChevronRight size={16}/></a>}
    </nav>}
  </div>
}

function Summary({stats}:{stats:Stats}) {
  const {total,accepted,partial,pending}=stats
  const groups:[string,string,number][]=[
    ['accepted','Chính xác',accepted],['partial','Đúng một phần',partial],
    ['failed','Kết quả khác',total-accepted-partial-pending],['pending','Đang xử lý',pending],
  ]
  return <section className="sb-box sb-stats">
    <h2><ChartNoAxesColumn size={17}/>Thống kê</h2>
    <div className="sb-stats-inner">
      <div className="row between"><strong>{count(total)} lượt</strong><small>{(100*accepted/(total||1)).toFixed(1)}% AC</small></div>
      <div className="sb-bar" aria-hidden="true">
        {groups.map(([tone,,n])=><span key={tone} className={'sb-'+tone} style={{flexGrow:n}}/>)}
      </div>
      {groups.map(([tone,label,n])=><div className="sb-stat" key={tone}>
        <i className={'sb-'+tone}/>{label}<b>{count(n)}</b>
      </div>)}
    </div>
  </section>
}

const listUrl=(params:URLSearchParams)=>'#/submissions'+(params.size?'?'+params:'')

export default function SubmissionFeed({parts,user,requireLogin}:PageProps) {
  const params=new URLSearchParams(location.hash.split('?')[1])
  // Links from the problem editor can be scoped to a specific contest entry.
  if(parts[1]){
    params.set('problem',parts[1])
    if(user)params.set('mine','1')
    if(parts[2])params.set('entry',parts[2])
  }
  const mine=params.get('mine')==='1'
  const scope=params.get('entry')||''
  const [automatic,toggle]=useState(Number(params.get('page')||1)===1)
  const [expanded,expand]=useState(false)
  const query=params.toString()
  const {data,error,reload}=useApi<Feed>(mine&&!user?null:'submissions?'+query,automatic?4000:0)
  function changePage(page:number) {
    const next=new URLSearchParams(params)
    next.set('page',String(page))
    return listUrl(next)
  }
  function tab(personal:boolean) {
    const next=new URLSearchParams(params)
    next.delete('page')
    next.delete('username')
    next.delete('entry')
    if(personal)next.set('mine','1')
    else next.delete('mine')
    return listUrl(next)
  }
  function filter(event:FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const next=new URLSearchParams()
    if(mine)next.set('mine','1')
    new FormData(event.currentTarget).forEach((value,key)=>{
      const text=String(value).trim()
      if(text)next.set(key,text)
    })
    if(params.has('problem')&&next.get('q')===params.get('problem')){
      next.delete('q')
      next.set('problem',params.get('problem')!)
    }
    if(location.hash===listUrl(next))reload()
    else go(listUrl(next).slice(2))
    expand(false)
  }
  const reset=mine?'#/submissions?mine=1':'#/submissions'
  const activeFilters=Array.from(params.keys()).filter(k=>!['page','mine'].includes(k)).length
  return <div className="sb-feed">
    <div className="sb-heading">
      <h1>{mine?'Bài nộp của tôi':'Tất cả bài nộp'}</h1>
      {(user||mine)&&<nav aria-label="Danh sách bài nộp">
        <a href={tab(false)} aria-current={!mine?'page':undefined}><List size={17}/>Tất cả</a>
        {user&&<a href={tab(true)} aria-current={mine?'page':undefined}><UserRound size={16}/>Của tôi</a>}
      </nav>}
    </div>
    {mine&&!user?<div className="card stack">
      <p>Đăng nhập để xem lịch sử nộp bài của bạn.</p>
      <UiButton variant="default" size="default" className="btn primary" onClick={requireLogin}>Đăng nhập</UiButton>
    </div>:<>
      <div className="sb-controls">
        <div className="row">
          <UiButton variant="option" size="fit" className="sb-toggle" aria-pressed={automatic} onClick={()=>toggle(!automatic)}
            title={automatic?'Tạm dừng cập nhật':'Bật cập nhật tự động'}>
            {automatic?<Pause size={13}/>:<Play size={13}/>}
            {automatic?'Tự cập nhật':'Đã tạm dừng'}
          </UiButton>
          <UiButton variant="ghost" size="icon" className="icon" aria-label="Làm mới bài nộp" title="Làm mới" onClick={reload}><RefreshCw size={16}/></UiButton>
        </div>
        <UiButton variant="outline" size="default" className="btn sb-mobile" aria-controls="submission-filters" aria-expanded={expanded}
          onClick={()=>expand(!expanded)}><SlidersHorizontal size={15}/>Bộ lọc{activeFilters?' ('+activeFilters+')':''}</UiButton>
      </div>
      <div className="sb-layout">
        <div className="sb-list">
          {error||!data?<Pending label="Đang tải bài nộp…" error={error} retry={reload}/>:<>
            <Pager data={data} link={changePage}/>
            <details className="sb-legend">
              <summary>AC, WA, TLE là gì?</summary>
              <dl>{Object.entries(names).filter(([code])=>code!=='RUN').map(([code,label])=>
                <div key={code}><dt>{code}</dt><dd>{label}</dd></div>)}</dl>
            </details>
            {data.items.length?<ol className="sb-rows" aria-label="Các lượt nộp">
              {data.items.map(s=><SubmissionRow key={s.id} item={s} now={data.now} filters={query}/>)}
            </ol>:<div className="card empty" role="status">Chưa có bài nộp phù hợp.
              {!!activeFilters&&<> <a className="link" href={reset}>Xóa bộ lọc</a></>}
            </div>}
            {data.pages>1&&<Pager data={data} link={changePage}/>}
          </>}
        </div>
        <MobileFilters open={expanded} toggle={expand}><aside id="submission-filters" className={expanded?'sb-sidebar expanded':'sb-sidebar'}>
          <section className="sb-box">
            <h2><SlidersHorizontal size={17}/>Lọc bài nộp</h2>
            <form onSubmit={filter} className="sb-form">
              <label>Trạng thái
                <UiNativeSelect inline name="verdict" defaultValue={params.get('verdict')||''}>
                  <option value="">Mọi trạng thái</option>
                  {Object.entries(names).filter(([key])=>key!=='RUN').map(([key,name])=>
                    <option key={key} value={key}>{key} · {name}</option>)}
                </UiNativeSelect>
              </label>
              <label>Ngôn ngữ
                <UiNativeSelect inline name="language" defaultValue={params.get('language')||''} key={data?'loaded':'initial'}>
                  <option value="">Mọi ngôn ngữ</option>
                  {Object.keys(data?.languages??{}).map(lang=><option key={lang} value={lang}>{languageName(lang)}</option>)}
                </UiNativeSelect>
              </label>
              <label>Bài tập
                <UiInput type="search" name="q" maxLength={180} placeholder="Tên hoặc mã bài"
                  defaultValue={params.get('problem')||params.get('q')||''}/>
              </label>
              {mine?<label>Phạm vi bài nộp
                <UiNativeSelect inline name="entry" defaultValue={scope}>
                  <option value="">Tất cả bài nộp</option>
                  <option value="practice">Luyện tập</option>
                  <option value="contest">Trong cuộc thi</option>
                  {/^\d+$/.test(scope)&&<option value={scope}>Phiên thi đã chọn</option>}
                </UiNativeSelect>
              </label>:<label>Người nộp
                <UiInput name="username" placeholder="Tên đăng nhập" maxLength={150} defaultValue={params.get('username')||''}/>
              </label>}
              <label>Sắp xếp
                <UiNativeSelect inline name="best" defaultValue={params.get('best')||''}>
                  <option value="">Mới nhất</option><option value="1">Tốt nhất mỗi người / bài</option>
                </UiNativeSelect>
              </label>
              <div className="row between">
                <UiButton variant="link" size="default" type="reset" className="link" onClick={()=>{if(location.hash!==reset)go(reset.slice(2))}}>Xóa bộ lọc</UiButton>
                <UiButton variant="default" size="default" className="btn primary" type="submit">Áp dụng</UiButton>
              </div>
            </form>
          </section>
          {data&&<Summary stats={data.stats}/>}
        </aside></MobileFilters>
      </div>
    </>}
  </div>
}
