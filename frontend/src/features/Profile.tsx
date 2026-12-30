import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {Button as UiButton} from '@/components/ui/button'
import {Input as UiInput} from '@/components/ui/input'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import {Table as UiTable} from '@/components/ui/table'
import { Pending } from '../Feedback'
import './Profile.css'
import { useEffect, useRef, useState } from 'react'
import {
  ArrowUpRight, BookOpen, CalendarDays, Check, CheckCheck, ChevronRight, CircleCheck, ClipboardCheck,
  Clock3, Code2, Copy, Flame, Gem, ListChecks, MessageSquare, PenLine, Route, Share2, Trophy,
} from 'lucide-react'
import { useApi, dateTime, type PageProps } from '../api/client'
import { Achievements, Practice, Rating } from './ProfileCharts'
import { Avatar, AvatarEditor } from './Avatar'
import { languageName as language } from './languages'

type Exercise={code:string;title:string}
type Submission=Exercise & {id:number;created:string;language:string;verdict:string}
export type ProfileData={
  username:string; name:string; avatar_url:string|null; bio:string; joined:string; today:string
  solved:number; solved_rank:number|null; total:number; ac:number; partial:number; attempting:number
  practice:{level:string;solved:number;total:number;beats:number|null}[]
  rating:number|null; level:string|null; rating_rank:number|null; distribution:Record<string,number>
  history:{contest:number;title:string;end:string;rank:number;rating:number}[]
  pp:number; breakdown:(Exercise & {points:number;weight:number})[]
  days:Record<string,number>; activity:Record<string,number>; streak:number; longest_streak:number
  topics:Record<string,number>; languages:Record<string,number>
  recent_ac:Submission[]; recent_attempts:Submission[]; recent_shared:Submission[]
  comment_count:number; comments:{id:number;created:string;problem__code:string;problem__title:string}[]
}
const number=(n:number)=>n.toLocaleString('vi-VN')
const submissionUrl=(p:ProfileData)=>'#/submissions?username='+encodeURIComponent(p.username)
const day=86400000
const time=new Intl.RelativeTimeFormat('vi-VN',{numeric:'auto'})
function relative(created:string,today:string){
  const days=Math.max(0,(Date.parse(today)-Date.parse(new Date(Date.parse(created)+7*3600000).toISOString().slice(0,10)))/day)
  return days<30?time.format(-days,'day'):days<365?time.format(-Math.floor(days/30),'month'):time.format(-Math.floor(days/365),'year')
}

function Identity({p,user,refresh}:{p:ProfileData} & Pick<PageProps,'user'|'refresh'>){
  const own=user?.username===p.username
  const [copy,state]=useState<'idle'|'copied'|'failed'>('idle')
  useEffect(()=>{
    if(copy!=='copied')return
    const timer=setTimeout(()=>state('idle'),2500)
    return ()=>clearTimeout(timer)
  },[copy])
  const url=location.href.split('#')[0]+'#/profile/'+encodeURIComponent(p.username)
  const stats=[
    [Gem,'Điểm luyện tập',number(p.pp),'#418df7'],
    [CheckCheck,'Lượt AC',number(p.ac)+' / '+number(p.total),'#0ab689'],
    [ListChecks,'Đúng một phần',number(p.partial),'#e69511'],
    [MessageSquare,'Bình luận',number(p.comment_count),'#8874dc'],
  ] as const
  return <aside className="pf-identity">
    <section className="pf-intro">
      <div className="pf-person">
        {own?<AvatarEditor user={user} refresh={refresh}/>:<Avatar name={p.username} url={p.avatar_url}/>}
        <div><h1>{p.name||p.username}</h1><small>@{p.username}</small>
          <a className="pf-rank" href="#/rankings" title="Xếp hạng theo số bài đã giải">
            Hạng giải bài <b>{p.solved_rank?'#'+number(p.solved_rank):'—'}</b></a>
        </div>
      </div>
      {p.bio&&<p className="pf-bio">{p.bio}</p>}
      <div className="pf-joined"><CalendarDays size={15}/>Tham gia từ {p.joined.slice(5,7)}/{p.joined.slice(0,4)}</div>
      <div className="pf-actions">
        {own?<a href="#/account"><PenLine size={15}/>Chỉnh sửa hồ sơ</a>
        :<a href={submissionUrl(p)}><ClipboardCheck size={16}/>Xem bài nộp</a>}
        <UiButton variant="ghost" size="icon-sm" title="Sao chép liên kết hồ sơ" aria-label="Sao chép liên kết hồ sơ" onClick={async()=>{
          try{await navigator.clipboard.writeText(url);state('copied')}catch{state('failed')}
        }}>{copy==='copied'?<Check size={17}/>:<Share2 size={17}/>}</UiButton>
      </div>
      {copy==='copied'&&<small role="status">Đã sao chép liên kết</small>}
      {copy==='failed'&&<UiInput aria-label="Liên kết hồ sơ" value={url} readOnly onFocus={e=>e.target.select()}/>}
      {own&&<a href="#/learn" className="pf-learn"><Route size={16}/>Lộ trình của tôi<ChevronRight size={14}/></a>}
    </section>
    <section className="pf-summary"><h2>Thống kê luyện tập</h2>
      {stats.map(([Icon,label,value,color])=><div className="pf-count" key={label}>
        <Icon size={16} color={color}/><span>{label}</span><b>{value}</b></div>)}
    </section>
    <section className="pf-langs"><h2>Ngôn ngữ</h2>
      {Object.entries(p.languages).sort((a,b)=>b[1]-a[1]).map(([key,n])=>
        <div key={key} className="pf-count"><code>{language(key)}</code><span><b>{number(n)}</b> bài đã giải</span></div>)}
      {!p.solved&&<small>Chưa có bài đạt AC.</small>}
    </section>
    <section className="pf-skills"><h2>Chủ đề đã giải</h2>
      <div>{Object.entries(p.topics).sort((a,b)=>b[1]-a[1]).map(([name,n])=>
        <span key={name}>{name} <b>×{number(n)}</b></span>)}</div>
      {!p.solved&&<a href="#/problems">Khám phá kho bài <ArrowUpRight size={14}/></a>}
    </section>
  </aside>
}

function Activity({p}:{p:ProfileData}){
  const [year,setYear]=useState('')
  const [hover,pick]=useState('')
  const scroller=useRef<HTMLDivElement>(null)
  const today=Date.parse(p.today)
  const end=year?Date.parse(year+'-12-31'):today
  const start=year?Date.parse(year+'-01-01'):end-364*day
  const years=Array.from(new Set([p.today.slice(0,4),...Object.keys(p.activity).map(date=>date.slice(0,4))])).sort().reverse()
  const months=new Map<string,{dates:string[];offset:number}>()
  let count=0,active=0
  for(let t=start;t<=end;t+=day){
    const dt=new Date(t),date=dt.toISOString().slice(0,10),month=date.slice(0,7)
    if(!months.has(month))months.set(month,{dates:[],offset:(dt.getUTCDay()+6)%7})
    months.get(month)!.dates.push(date)
    if(p.activity[date]){count+=p.activity[date];active++}
  }
  useEffect(()=>{
    const el=scroller.current!
    const resize=new ResizeObserver(()=>{
      const current=el.querySelector<HTMLElement>('[data-today]')
      el.scrollLeft=current?current.getBoundingClientRect().right-el.getBoundingClientRect().left+el.scrollLeft-el.clientWidth+12:0
    })
    resize.observe(el)
    return ()=>resize.disconnect()
  },[year])
  const describe=(date:string)=>date.split('-').reverse().join('/')+' · '+(p.activity[date]||0)+' lượt nộp · '+(p.days[date]||0)+' AC'
  return <section className="pf-card pf-activity" aria-label="Lịch hoạt động">
    <div className="pf-between"><h2><strong>{number(count)}</strong> lượt nộp {year?'năm '+year:'trong 365 ngày qua'}</h2>
      <UiNativeSelect inline aria-label="Năm hoạt động" value={year} onChange={e=>{setYear(e.target.value);pick('')}}>
        <option value="">Hiện tại</option>{years.map(y=><option key={y}>{y}</option>)}
      </UiNativeSelect>
    </div>
    <div className="pf-streak">
      <span>Ngày hoạt động <b>{active}</b></span>
      <span><Flame size={14}/>Chuỗi AC <b>{p.streak} ngày</b></span>
      <span>Kỷ lục <b>{p.longest_streak} ngày</b></span>
    </div>
    <div className="pf-scroll" ref={scroller} onMouseLeave={()=>pick('')}>
      <div className="pf-year">{Array.from(months,([month,{dates,offset}])=>{
        const weeks=Math.ceil((dates.length+offset)/7)
        return <div className="pf-month" key={month} style={{flex:weeks}}>
          <div style={{gridTemplateColumns:'repeat('+weeks+',1fr)'}}>
            {dates.map((date,i)=>{
              const n=p.activity[date]||0
              const style={gridRow:1+(i+offset)%7,gridColumn:1+Math.floor((i+offset)/7)}
              if(date>p.today)return <i key={date} className="pf-future" style={style}/>
              return <span key={date} style={style} data-today={date===p.today||undefined}
                title={describe(date)} data-heat={n>=8?4:n>=4?3:n>=2?2:n}
                onMouseEnter={()=>pick(date)} onClick={()=>pick(date)}/>
            })}
          </div>
          <small>{weeks>2?'T'+Number(month.slice(5)):''}</small>
        </div>
      })}</div>
    </div>
    <div className="pf-legend"><small>{hover?describe(hover):'Luyện tập công khai · UTC+7'}</small>
      <span>Ít {[0,1,2,3,4].map(i=><i key={i} data-heat={i}/>)} Nhiều</span>
    </div>
  </section>
}

const tabs=[
  ['ac','AC gần đây',ClipboardCheck],['trying','Đang làm',Clock3],['shared','Mã chia sẻ',Code2],
  ['rating','Kỳ thi',Trophy],['pp','Điểm PP',Gem],['comments','Bình luận',MessageSquare],
] as const
type Tab=typeof tabs[number][0]

function Records({p}:{p:ProfileData}){
  const [tab,choose]=useState<Tab>('ac')
  const items=tab==='ac'?p.recent_ac:tab==='trying'?p.recent_attempts:p.recent_shared
  const stamp=(date:string)=><time dateTime={date} title={dateTime(date)}>{relative(date,p.today)}</time>
  const problem=(s:Exercise)=><a href={'#/problem/'+encodeURIComponent(s.code)}>{s.title}</a>
  const empty=(label:string)=><div className="pf-empty"><BookOpen size={20}/>{label}</div>
  return <Tabs className="pf-card pf-records view-tabs" value={tab} onValueChange={value=>choose(value as Tab)}>
    <div className="pf-between">
      <TabsList className="pf-tabs" aria-label="Hoạt động cá nhân">
        {tabs.map(([id,title,Icon])=><TabsTrigger key={id} value={id}><Icon size={16}/>{title}</TabsTrigger>)}
      </TabsList>
      <a className="pf-all" href={submissionUrl(p)}>Tất cả bài nộp <ChevronRight size={15}/></a></div>
    <TabsContent value={tab}>
      {tab==='rating'?p.history.length?<div className="pf-table"><UiTable embedded>
        <thead><tr><th>Kỳ thi</th><th>Hạng</th><th>Rating</th><th>Thay đổi</th></tr></thead>
        <tbody>{p.history.map((event,i)=>{
          const delta=i?event.rating-p.history[i-1].rating:null
          return <tr key={event.contest}><td><a href={'#/contests/'+event.contest}>{event.title}</a></td>
            <td>#{event.rank}</td><td>{event.rating}</td><td>{delta==null?'—':(delta>0?'+':'')+delta}</td></tr>
        }).reverse()}</tbody></UiTable></div>:empty('Chưa có kỳ thi tính rating.')
      :tab==='pp'?<>
        <details><summary>Cách tính điểm luyện tập · {number(p.pp)} PP</summary>
          <p>Tính tối đa 300 bài có điểm cao nhất. Trọng số mỗi vị trí bằng 98,514% vị trí trước. Mỗi bài đạt AC được cộng 0,05 điểm.</p>
        </details>
        {!!p.breakdown.length&&<div className="pf-table"><UiTable embedded><thead><tr><th>Bài tập</th><th>Điểm tốt nhất</th><th>Trọng số</th><th>Đóng góp</th></tr></thead>
          <tbody>{p.breakdown.map(s=><tr key={s.code}><td>{problem(s)}</td><td>{s.points}</td><td>{s.weight.toFixed(4)}</td><td>{(s.weight*s.points).toFixed(3)}</td></tr>)}</tbody>
        </UiTable></div>}
      </>:tab==='comments'?p.comments.length?p.comments.map(c=><div className="pf-record" key={c.id}>
        <a href={'#/problem/'+encodeURIComponent(c.problem__code)+'?discussion=1'}>{c.problem__title}</a>{stamp(c.created)}
      </div>):empty('Chưa có bình luận công khai.')
      :items.length?items.map(s=><div className="pf-record" key={s.id}>
        {problem(s)}
        <a className="pf-result" href={'#/submission/'+s.id} title={'Bài nộp #'+s.id}
          aria-label={'Bài nộp #'+s.id+' · '+s.verdict+' · '+language(s.language)}>
          {tab==='shared'?<Copy size={14}/>:s.verdict==='AC'?<CircleCheck size={14}/>:s.verdict} <span>{language(s.language)}</span>
        </a>{stamp(s.created)}
      </div>):empty(tab==='ac'?'Chưa có bài luyện tập đạt AC.':tab==='trying'?'Không có bài đang làm.':'Chưa có mã nguồn được chia sẻ.')}
    </TabsContent>
  </Tabs>
}

export default function Profile({parts,user,refresh}:PageProps){
  const {data:p,error,reload}=useApi<ProfileData>('profile/'+encodeURIComponent(parts[1]))
  if(!p)return <Pending error={error} retry={reload} label="Đang tải hồ sơ…"/>
  return <div className="pf-layout">
    <Identity p={p} user={user} refresh={refresh}/>
    <div className="pf-stats">
      <Rating p={p}/>
      <div className="pf-pair"><Practice p={p}/><Achievements p={p}/></div>
      <Activity p={p}/>
      <Records p={p}/>
    </div>
  </div>
}
