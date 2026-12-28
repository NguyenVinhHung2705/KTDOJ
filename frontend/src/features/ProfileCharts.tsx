import {Modal} from '@/components/Modal'
import {Button as UiButton} from '@/components/ui/button'
import { useId, useState } from 'react'
import { ArrowRight, BadgeCheck, BookOpen, Check, Code2, Crown, Flame, LockKeyhole, Medal, Shield, Star, Target, Trophy, X, Zap } from 'lucide-react'
import type { ProfileData } from './Profile'

type Props={p:ProfileData}
const number=(n:number)=>n.toLocaleString('vi-VN')

function Timeline({p}:{p:ProfileData}){
  const rows=p.history
  const [active,select]=useState<number|null>(null)
  if(!rows.length)return <div className="pf-no-rating">
    <Trophy size={24} strokeWidth={1.5}/>
    <span>Chưa tham gia kỳ thi tính rating</span>
    <a href="#/contests">Xem cuộc thi <ArrowRight size={14}/></a>
  </div>
  const ratings=rows.map(r=>r.rating)
  const low=Math.min(...ratings),high=Math.max(...ratings)
  const points=ratings.map((r,i)=>[rows.length===1?200:6+388*i/(rows.length-1),high===low?50:80-60*(r-low)/(high-low)])
  const current=active??rows.length-1
  const [x,y]=points[current]
  const event=rows[current]
  return <div className="pf-timeline" onMouseLeave={()=>select(null)}>
    <div className="pf-between"><small>{active===null?'Cao nhất '+number(high):event.title+' · #'+event.rank}</small>
      <b>{number(event.rating)}</b></div>
    <svg viewBox="0 0 400 100" preserveAspectRatio="none" aria-label="Biểu đồ rating theo kỳ thi" role="img"
      onMouseMove={e=>{
        const box=e.currentTarget.getBoundingClientRect()
        const at=Math.round(((e.clientX-box.left)*400/box.width-6)/388*(rows.length-1))
        select(Math.max(0,Math.min(rows.length-1,at)))
      }}>
      <path d="M0 20H400 M0 80H400" stroke="var(--pf-border)" strokeDasharray="4 3"/>
      <polyline points={points.map(point=>point.join(',')).join(' ')} fill="none" stroke="var(--pf-amber)" strokeWidth="2" vectorEffect="non-scaling-stroke"/>
      <path d={'M'+x+' 0V100'} stroke="var(--pf-dim)" strokeDasharray="3 3"/>
      <circle cx={x} cy={y} r="4" stroke="var(--pf-amber)" strokeWidth="2" fill="var(--pf-card)"/>
    </svg>
    <div className="pf-between"><small>{rows[0].end.slice(0,4)}</small>
      <small>{new Date(event.end).toLocaleDateString('vi-VN',{timeZone:'Asia/Ho_Chi_Minh'})}</small></div>
  </div>
}

function Distribution({p}:{p:ProfileData}){
  const [hover,pick]=useState<number|null>(null)
  const rated=p.rating!==null, value=p.rating??p.solved
  const rank=rated?p.rating_rank:p.solved_rank
  const scores=Object.entries(p.distribution).map(([key,count])=>({score:Number(key),count}))
  const total=scores.reduce((sum,b)=>sum+b.count,0)
  const minimum=rated?Math.floor(Math.min(value,...scores.map(b=>b.score))/100)*100:0
  const maximum=Math.max(value,...scores.map(b=>b.score))
  const width=Math.max(1,Math.ceil((maximum-minimum+1)/24))
  const buckets=Array.from({length:24},()=>0)
  for(const b of scores)buckets[Math.floor((b.score-minimum)/width)]+=b.count
  const peak=Math.max(1,...buckets)
  const current=Math.floor((value-minimum)/width)
  function caption(i:number){
    const start=minimum+i*width
    return start+(width===1?'':'–'+(start+width-1))+(rated?' rating':' bài')+' · '+buckets[i]+' người'
  }
  return <div className="pf-histogram">
    <small>{rated?'Top theo rating':'Top theo số bài đã giải'}</small>
    <strong>{rank&&total?(100*rank/total).toLocaleString('vi-VN',{minimumFractionDigits:2,maximumFractionDigits:2})+'%':'—'}</strong>
    <div className="pf-bars" onMouseLeave={()=>pick(null)} role="img" aria-label={rated?'Phân bố rating':'Phân bố số bài đã giải'}>
      {buckets.map((count,i)=><span key={i} title={caption(i)} onMouseEnter={()=>pick(i)} onClick={()=>pick(i)}>
        <i className={rank&&i===current?'pf-highlight':''} style={{height:(count?Math.max(8,count*100/peak):3)+'%'}}/>
      </span>)}
    </div>
    <small>{hover!==null?caption(hover):!total?'Chưa có dữ liệu xếp hạng':
      (rank?'Hạng '+number(rank)+' / ':'')+number(total)+' người'+(rated?' có rating':' trên KTDOJ')}</small>
  </div>
}

export function Rating({p}:Props){
  return <section className="pf-card pf-rating" aria-label="Rating thi đấu">
    <div className="pf-chart">
      <div className="pf-rating-meta">
        <div><small>Rating thi đấu</small><strong>{p.rating===null?'—':number(p.rating)}</strong></div>
        <Shield size={32} fill="currentColor" strokeWidth={1}/>
        <div><small>Cấp độ</small><b>{p.level||'—'}</b></div>
        <div><small>Xếp hạng</small><b>{p.rating_rank?'#'+number(p.rating_rank):'—'}</b></div>
        <div><small>Đã thi</small><b>{p.history.length}</b></div>
      </div>
      <Timeline p={p}/>
    </div>
    <Distribution p={p}/>
  </section>
}

export function Practice({p}:Props){
  const total=p.practice.reduce((n,item)=>n+item.total,0)
  const [hover,setHover]=useState<number|null>(null)
  const [choice,setChoice]=useState<number|null>(null)
  const active=hover??choice
  const selected=active===null?null:p.practice[active]
  const percent=selected?.beats?.toFixed(2).split('.')
  return <section className="pf-card pf-practice" aria-label="Tiến độ luyện tập">
    <div className="pf-dial">
      <svg viewBox="0 0 180 180" aria-hidden="true">
        {selected&&<circle cx="90" cy="90" r="79" pathLength="360" transform="rotate(135 90 90)"
          stroke="var(--pf-hover)" strokeLinecap="round" strokeWidth="6" fill="none" strokeDasharray="264 360"/>}
        {p.practice.map(({level,solved,total,beats},i)=>{
          const progress=selected?(active===i?(beats??0)/100:0):(total?solved/total:0)
          return <g key={level} className={'pf-level-'+i} transform={'rotate('+(135+90*i)+' 90 90)'}
            stroke="currentColor" strokeLinecap="round" strokeWidth="6" fill="none">
            {!selected&&<circle cx="90" cy="90" r="79" pathLength="360" strokeDasharray="84 276" opacity=".22"/>}
            <circle className="pf-progress" cx="90" cy="90" r="79" pathLength="360" opacity={progress?1:0}
              strokeDasharray={84*progress+' 360'}/>
          </g>
        })}
      </svg>
      {selected?<div className="pf-comparison">
        {percent?<><div>Vượt qua</div><strong>{percent[0]}</strong><span>.{percent[1]}%</span></>
          :<div>Chưa đủ dữ liệu</div>}
      </div>:<div><strong>{number(p.solved)}</strong><small>/{number(total)}</small>
        <div><Check color="var(--pf-green)" size={14}/> Đã giải</div></div>}
      <small>{number(p.attempting)} đang làm</small>
    </div>
    <div className="pf-levels" onKeyDown={e=>{if(e.key==='Escape'){setHover(null);setChoice(null)}}}>
      {p.practice.map(({level,solved,total,beats},i)=><UiButton variant="embedded" size="embedded" type="button" key={level}
        aria-pressed={active===i}
        aria-label={level+', đã giải '+solved+'/'+total+(beats==null?', chưa đủ dữ liệu so sánh':', vượt qua '+beats.toFixed(2)+'% học viên khác')}
        onPointerEnter={e=>{if(e.pointerType==='mouse')setHover(i)}}
        onPointerLeave={()=>setHover(null)}
        onFocus={e=>{if(e.currentTarget.matches(':focus-visible'))setChoice(i)}}
        onBlur={()=>setChoice(null)}
        onClick={e=>{
          if(hover!==null)return
          e.currentTarget.focus({preventScroll:true})
          setChoice(choice===i?null:i)
        }}>
        <span className={'pf-level-'+i}>{level}</span><b>{number(solved)}/{number(total)}</b>
      </UiButton>)}
    </div>
  </section>
}

function milestones(p:ProfileData) {
  return [
    {title:'Khởi đầu',hint:'Giải bài đầu tiên',won:p.solved>0,icon:Zap,hue:205},
    {title:'Bền bỉ',hint:'Đạt AC trong 3 ngày liên tiếp',won:p.longest_streak>=3,icon:Flame,hue:24},
    {title:'Đa ngôn ngữ',hint:'Đạt AC với ít nhất 2 ngôn ngữ',won:Object.values(p.languages).filter(n=>n>0).length>=2,icon:Code2,hue:268},
    {title:'Chinh phục 10',hint:'Giải 10 bài khác nhau',won:p.solved>=10,icon:Target,hue:168},
    {title:'Vào đấu trường',hint:'Có rating chính thức',won:p.history.length>0,icon:Trophy,hue:43},
    {title:'Vượt thử thách',hint:'Giải một bài khó',won:p.practice[2]?.solved>0,icon:Medal,hue:340},
    {title:'Khám phá',hint:'Giải bài ở 3 chủ đề',won:Object.keys(p.topics).length>=3,icon:BookOpen,hue:183},
    {title:'Một tuần AC',hint:'Đạt AC trong 7 ngày liên tiếp',won:p.longest_streak>=7,icon:Star,hue:252},
    {title:'Chinh phục 50',hint:'Giải 50 bài khác nhau',won:p.solved>=50,icon:BadgeCheck,hue:121},
    {title:'Cột mốc 100',hint:'Giải 100 bài khác nhau',won:p.solved>=100,icon:Crown,hue:37},
  ]
}
type Badge=ReturnType<typeof milestones>[number]

function Emblem({item}:{item:Badge}){
  const id=useId()
  const {icon:Icon,hue,won}=item
  return <span className={'pf-gem'+(won?'':' locked')} title={item.title+' · '+item.hint}>
    <svg viewBox="0 0 84 94" aria-hidden="true">
      <defs>
        <linearGradient id={id} x1="0" x2=".75" y1="0" y2="1">
          <stop stopColor={'hsl('+hue+' 96% 81%)'}/><stop offset=".58" stopColor={'hsl('+hue+' 85% 54%)'}/>
          <stop offset="1" stopColor={'hsl('+hue+' 72% 33%)'}/>
        </linearGradient>
      </defs>
      <path d="M38 3Q42 1 46 3L78 21Q82 24 82 29V65Q82 70 78 73L46 91Q42 93 38 91L6 73Q2 70 2 65V29Q2 24 6 21Z"
        fill={'url(#'+id+')'} stroke={'hsl('+hue+' 60% 36%)'} strokeWidth="1.5"/>
      <path d="M42 9 76 28V66L42 85 8 66V28Z" fill="#0002" stroke="white" strokeOpacity=".75" strokeWidth="2"/>
      <path d="M42 9 76 28 8 58V28Z" fill="white" opacity=".18"/>
      <path d="M8 66 42 72 76 66 42 85Z" fill="white" opacity=".26"/>
      <Icon x="21" y="25" size={42} color="white" strokeWidth={2.1} fill="white" fillOpacity=".12"/>
    </svg>
    {!won&&<LockKeyhole size={14}/>}
  </span>
}

export function Achievements({p}:Props) {
  const [open,toggle]=useState(false)
  const list=milestones(p)
  const earned=list.filter(b=>b.won), locked=list.filter(b=>!b.won)
  const featured=[...earned.slice(-3).reverse(),...locked].slice(0,3)
  return <section className="pf-card pf-badges">
    <UiButton variant="embedded" size="embedded" className="pf-between" aria-label="Xem tất cả huy hiệu" onClick={()=>toggle(true)}>
      <span><small>Huy hiệu</small><strong>{earned.length}</strong></span><ArrowRight size={22}/></UiButton>
    <div className="pf-emblems">{featured.map(b=><Emblem key={b.title} item={b}/>)}</div>
    <small>{earned.length?'Huy hiệu nổi bật':'Huy hiệu tiếp theo'}</small>
    <b>{earned.length?featured[0].title:featured[0].hint}</b>
    {open&&<Modal className="pf-collection" close={()=>toggle(false)} title="Bộ sưu tập huy hiệu">
      <div className="pf-between"><h2>Huy hiệu · {earned.length}/{list.length}</h2>
        <UiButton variant="embedded" size="embedded" aria-label="Đóng" onClick={()=>toggle(false)}><X size={20}/></UiButton></div>
      <div>{list.map(b=><div key={b.title}>
        <Emblem item={b}/><div><b>{b.title}</b><small>{b.hint}</small></div>
        {b.won?<Check size={18} color="var(--pf-green)" aria-label="Đã đạt"/>:<LockKeyhole size={15} aria-label="Chưa đạt"/>}
      </div>)}</div>
    </Modal>}
  </section>
}
