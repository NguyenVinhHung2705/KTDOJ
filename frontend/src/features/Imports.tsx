import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Checkbox } from '@/components/ui/checkbox'
import {Badge as UiBadge} from '@/components/ui/badge'
import {Button as UiButton} from '@/components/ui/button'
import {Textarea as UiTextarea} from '@/components/ui/textarea'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import {Input as UiInput} from '@/components/ui/input'
import { Pending, SignInPrompt } from '../Feedback'
import { useEffect, useState } from 'react'
import { ArrowLeft, ArrowUpRight, RefreshCw } from 'lucide-react'
import { api, useApi, dateTime, go, type PageProps } from '../api/client'
import ProblemContent from './ProblemContent'
import { compactVnoj } from './scoringTable'
import ImportCrawl from './ImportCrawl'
import { cppCompilers, languageName } from './languages'
import ImportAISettings, { type AISettings } from './ImportAISettings'
import { AskAI, Subtasks, type Group } from './ImportReview'
import './Imports.css'

const base='manage/imports'
const states:Record<string,string>={auto_pending:'Chờ tự động',automating:'Đang tự động',ai_pending:'Chờ AI',ai_running:'AI đang xử lý',published:'Đã công khai',queued:'Đang chờ',downloading:'Đang tải',translating:'Đang dịch',
  generating:'Đang sinh test',pending:'Chờ chấm',verifying:'Đang chấm',review:'Chờ duyệt',
  links:'Chọn bài',failed:'Lỗi',duplicate:'Trùng',cancelled:'Đã hủy',draft:'Đã tạo nháp',invalid:'URL sai'}
const sources:Record<string,string>={cf:'Codeforces',vnoj:'VNOJ',cses:'CSES',yosupo:'Library Checker',icpc:'ICPC Nhật Bản'}
const origins:Record<string,string>={sample:'Ví dụ gốc',generated:'Tự sinh',official:'Chính thức',manual:'Thủ công'}
const active=['queued','downloading','translating','generating','pending','verifying','ai_pending','ai_running','auto_pending','automating']
const stages:Record<string,string>={download:'Tải đề',prepare:'Chuẩn bị',solution:'Biên tập và viết lời giải',alternate:'Giải độc lập',design:'Thiết kế test',validate:'Kiểm tra dữ liệu',generate:'Sinh test',verify:'Chấm đối chiếu',published:'Đã công khai'}
const categories:Record<string,string>={minimum:'nhỏ nhất',boundary:'biên',special:'đặc biệt',adversarial:'phản ví dụ',random:'ngẫu nhiên',maximum:'lớn nhất',overflow:'tràn số'}
type Progress={stage?:string;calls?:number;repair?:string;done?:number;total?:number;coverage?:string[];runs?:Record<string,{verdict:string}>}
function ProgressInfo({value:p,detail=false}:{value?:Progress;detail?:boolean}){
  if(!p?.stage)return null
  return <div className={detail?'bubble stack':''}>
    <small>{stages[p.stage]??p.stage} · AI {p.calls??0}/4{p.repair?' · Đã thử sửa':''}{p.total?' · '+(p.done??0)+' test ẩn':''}</small>
    {detail&&!!p.coverage?.length&&<div>Đã kiểm tra {p.coverage.map(k=>categories[k]??k).join(', ')}.</div>}
    {detail&&p.runs&&<div className="row">{Object.entries(p.runs).map(([key,r])=><UiBadge variant="secondary" className="badge" key={key}>
      {key==='reference'?'Mã chuẩn':key==='alternate'?'Đối chiếu':'Mã sai'} · {r.verdict}</UiBadge>)}</div>}
  </div>
}
type Info={id:number;url:string;provider:string;external_id:string;state:string;title:string;updated:string;
  ai_retry_at?:string|null;ai_resume?:boolean;ai_calls?:number
  counts:Record<string,number>;verdict:string;error:string;problem?:number;code?:string;selectable?:boolean;progress?:Progress;ai_model?:string}
type List={ai_ready:boolean;ai_notice?:string;auto_notice?:string;ai_settings?:AISettings;auto_sources:string[];max_memory:number;items:Info[];count:number;topics:{id:number;name:string}[];algorithms:{slug:string;title:string}[]}
type Pair={input?:string;output?:string;origin:string;sample:boolean;size:number}
function retryMessage(t:Info){
  if(!t.ai_retry_at)return ''
  const when=new Date(t.ai_retry_at).toLocaleString('vi-VN',{dateStyle:'short',timeStyle:'medium'})
  return 'HTTP 503 · Dịch vụ AI tạm bận. Tự thử lại từ '+when+(t.ai_resume?' · Đã lưu lời giải, chỉ sinh tiếp test.':'')
}
type Task=Info & {payload:Record<string,string|number>;programs?:Record<string,string>;original:any;tests:Pair[];groups:Group[];verification:any;ai:boolean;public_code:string}
const editorialList='https://oj.vnoi.info/problems/?has_public_editorial=1'
function VnojPages({page,more}:{page?:number;more?:boolean}){
  const [busy,lock]=useState(false),[error,warn]=useState('')
  async function open(n:number){
    lock(true);warn('')
    try{
      const url=editorialList+(n===1?'':'&page='+n)
      const {results:[row]}=await api(base,{urls:[url]})
      if(!row.id)throw Error(row.error||'Không thể mở danh sách này.')
      go('imports/'+row.id)
    }catch(e){warn((e as Error).message)}finally{lock(false)}
  }
  if(!page)return <div className="row">
    <UiButton variant="default" size="default" className="btn primary" disabled={busy} onClick={()=>open(1)}>Chọn bài từ VNOJ</UiButton>
    {error&&<span className="error">{error}</span>}
  </div>
  return <div className="row">
    {page>1&&<UiButton variant="outline" size="default" className="btn" disabled={busy} onClick={()=>open(page-1)}>Trang trước</UiButton>}
    <span>Trang {page}</span>
    {more&&<UiButton variant="outline" size="default" className="btn" disabled={busy} onClick={()=>open(page+1)}>Trang sau</UiButton>}
    {error&&<span className="error">{error}</span>}
  </div>
}
const fields=[['statement','Đề bài'],['input_format','Dữ liệu vào'],['output_format','Dữ liệu ra']]
const label=(t:Info)=>t.url.startsWith(editorialList)?'VNOJ có lời giải · Trang '+t.external_id.split('-')[1]:sources[t.provider]+' · '+t.external_id
const status=(t:Info)=><UiBadge variant="ghost" className={'badge '+(t.state==='failed'||t.state==='duplicate'?'level2':t.verdict==='AC'?'level0':'')}>{states[t.state]}</UiBadge>

function Preview({value,compact=false}:{value:any;compact?:boolean}) {
  return <div className="stack"><h3>{value.title}</h3>
    <ProblemContent statement={value.statement||''} input={value.input_format||''} output={value.output_format||''} compact={compact}/>
  </div>
}

function CaseView({task,index}:{task:Task;index:number}){
  const t=task.tests[index]
  const {data,error,reload}=useApi<Pair>(t.input==null?base+'/'+task.id+'/tests/'+index:null)
  const pair=t.input==null?data:t
  if(!pair)return <Pending error={error} retry={reload} label="Đang tải dữ liệu test…"/>
  return <div className="imp-grid">{(['input','output'] as const).map(k=><div className="bubble" key={k}>
    <b>{k==='input'?'Input':'Output'}</b><pre>{pair[k]}</pre></div>)}</div>
}

function PrivateReport({task}:{task:Task}){
  const [index,show]=useState(0),[opened,toggle]=useState(false)
  const published=task.state==='published'
  const programs:Record<string,string|number>={...task.programs,...(published?task.payload:{})}
  const labels=[['reference','Lời giải chuẩn'],['alternate','Lời giải đối chiếu'],['wrong','Lời giải sai'],
    ['generator','Bộ sinh test'],['validator','Bộ kiểm tra đầu vào']]
  if(!published&&!task.programs?.generator)return null
  return <details className="card" onToggle={e=>toggle(e.currentTarget.open)}>
    <summary>Dữ liệu kiểm chứng · chỉ dành cho quản trị</summary>
    {opened&&<div className="stack">
      {labels.map(([key,name])=>programs[key]?<details key={key}><summary>{name}</summary>
        <UiTextarea aria-label={name} className="imp-code" readOnly rows={10} value={programs[key]}/></details>:null)}
      {published&&task.tests.length>0&&<><label className="field">Xem test
        <UiNativeSelect inline value={index} onChange={e=>show(Number(e.target.value))}>
          {task.tests.map((t,i)=><option key={i} value={i}>#{i+1} · {origins[t.origin]} · {t.size} B</option>)}
        </UiNativeSelect></label>
        <CaseView key={index} task={task} index={index}/></>}
    </div>}
  </details>
}

function reviewFields(task:Task){
  const initial:Record<string,string|number>={scoring:'standard',points:100,...task.payload}
  if(task.provider==='vnoj'&&!task.original.edited){
    for(const [key] of fields){
      const value=initial[key]
      if(typeof value==='string'&&value===task.original[key])initial[key]=compactVnoj(value)
    }
  }
  return initial
}

function Review({task,list,send,busy,admin}:{task:Task;list:List;send:(action:string,data?:any)=>void;busy:boolean;admin:boolean}){
  const [initial]=useState(()=>reviewFields(task))
  const [p,set]=useState(initial)
  const [groups,setGroups]=useState<Group[]>(task.groups??[])
  const [remove,mark]=useState<number[]>([]),[pairs,change]=useState(''),[error,warn]=useState('')
  const [index,show]=useState(0),[confirmed,confirm]=useState(false),[tab,select]=useState('edit')
  const v=task.verification,src=task.original
  const dirty=JSON.stringify(p)!==JSON.stringify(initial)||!!pairs.trim()||remove.length>0||
    (p.scoring==='subtasks'&&JSON.stringify(groups)!==JSON.stringify(task.groups??[]))
  const hidden=task.tests.filter((_,i)=>!remove.includes(i)).flatMap((t,i)=>t.sample?[]:[i+1])
  const bind=(k:string,num=false)=>({value:p[k]??'',onChange:(e:{target:{value:string}})=>{
    set({...p,[k]:num?Number(e.target.value):e.target.value});confirm(false)
  }})
  function submit(action:string){
    try{
      const extra=pairs.trim()?JSON.parse(pairs):[]
      if(!Array.isArray(extra))throw Error()
      warn('');send(action,{payload:p,remove,extra,groups:p.scoring==='subtasks'?groups:undefined})
    }catch{warn('Kiểm tra lại mảng JSON chứa các test mới.')}
  }
  return <>
    {task.provider==='vnoj'&&<div className="imp-top">
      <a href={task.url+'/editorial'} target="_blank" rel="noreferrer">Xem lời giải trên VNOJ ↗</a>
      <small>{src.generator?'Bộ sinh test · '+src.generator:'Có thể tự sinh test trong mục Kiểm chứng'}</small>
    </div>}
    {src.judge_data&&<a href={src.judge_data} target="_blank" rel="noreferrer">Nguồn test chính thức</a>}
    {src.translation==='AI'&&<div className="notice">Đã nhận đề xuất AI. Đối chiếu nội dung, đáp án và ràng buộc từng nhóm trước khi duyệt.</div>}
    {src.warnings?.map((w:string,i:number)=><div className="notice" key={i}>{w}</div>)}
    {!src.unsupported&&<AskAI id={task.id} updated={task.updated} resume={task.ai_resume} ready={list.ai_ready} notice={list.ai_notice}
      lastCall={list.ai_ready&&!!list.auto_notice} disabled={busy} dirty={dirty} send={send}/>}
    <div className="card stack">
      <div className="imp-top"><h2>Thông tin bài</h2><small>Gốc · {src.seconds}s · {src.memory} MiB{src.via==='html'?' · HTML tải lên':''}</small></div>
      <div className="imp-grid imp-meta">
        <label className="field">Mã bài<UiInput {...bind('code')} maxLength={50}/></label>
        <label className="field">Chủ đề<UiNativeSelect inline {...bind('topic_id',true)}><option value={0}>Chọn chủ đề</option>
          {list.topics.map(t=><option key={t.id} value={t.id}>{t.name}</option>)}</UiNativeSelect></label>
        <label className="field">Độ khó<UiNativeSelect inline {...bind('difficulty')}>{['Dễ','Trung bình','Khó'].map(t=><option key={t}>{t}</option>)}</UiNativeSelect></label>
        <label className="field">Thời gian (0,1–10 giây)<UiInput type="number" min="0.1" max="10" step="any" {...bind('seconds',true)}/></label>
        <label className="field">Bộ nhớ (32–{list.max_memory} MiB)<UiInput type="number" min="32" max={list.max_memory} {...bind('memory',true)}/></label>
        <label className="field">Trực quan hóa<UiNativeSelect inline {...bind('algorithm')}><option value="">Chưa liên kết</option>
          {list.algorithms.map(a=><option key={a.slug} value={a.slug}>{a.title}</option>)}</UiNativeSelect></label>
        {Object.entries({author:'Tác giả',license:'Giấy phép',tags:'Thẻ'}).map(([k,name])=>
          <label key={k} className="field">{name}<UiInput {...bind(k)}/></label>)}
      </div>
    </div>
    <Tabs value={tab} onValueChange={select} className="card stack">
      <div className="imp-top"><h2>Bản tiếng Việt</h2>
        <TabsList aria-label="Bản tiếng Việt">
          {Object.entries({edit:'Soạn thảo',compare:'Đối chiếu',preview:'Xem trước'}).map(([key,name])=>
            <TabsTrigger key={key} value={key}>{name}</TabsTrigger>)}
        </TabsList>
      </div>
      <TabsContent value={tab} asChild>
        <div className={tab==='compare'?'imp-grid':''}>
          {tab==='compare'&&<Preview value={src} compact={task.provider==='vnoj'}/>}
          {tab==='preview'?<Preview value={p}/>:<div className="stack">
            <label className="field">Tên bài<UiInput {...bind('title')} maxLength={180}/></label>
            {fields.map(([k,name])=><label key={k} className="field">{name}<UiTextarea {...bind(k)} rows={k==='statement'?8:3}/></label>)}
          </div>}
        </div>
      </TabsContent>
    </Tabs>
    <div className="card stack">
      <label className="field">Hướng dẫn giải cho người học sau khi công khai<UiTextarea {...bind('solution')} rows={6} maxLength={30000}/></label>
      <div className="imp-top"><h2>Bộ test ({task.tests.length}/100)</h2>
        <small>{Object.entries(task.counts).map(([k,n])=>origins[k]+' '+n).join(' · ')} {src.generator&&' · '+src.generator}</small></div>
      <div className="imp-grid">
        <label className="field">Cách chấm<UiNativeSelect inline {...bind('scoring')}>
          <option value="standard">Điểm thành phần theo trọng số gốc</option>
          <option value="subtasks">Điểm theo subtask</option>
          <option value="all">Đúng toàn bộ mới có điểm</option>
        </UiNativeSelect></label>
        <label className="field">Tổng điểm bài<UiInput {...bind('points',true)} type="number" min={1} max={10000}/></label>
      </div>
      {p.scoring==='subtasks'&&<Subtasks groups={groups} hidden={hidden} points={Number(p.points)} onChange={g=>{setGroups(g);confirm(false)}}/>}
      {task.tests.length>0&&<>
        <div className="imp-filters"><UiNativeSelect inline aria-label="Chọn test" value={index} onChange={e=>show(+e.target.value)}>
          {task.tests.map((t,i)=><option value={i} key={i}>#{i+1} · {origins[t.origin]}{t.sample?' · mẫu':''} · {t.size} B{remove.includes(i)?' · sẽ bỏ':''}</option>)}
        </UiNativeSelect>
        {task.tests[index].origin!=='official'&&<label className="imp-check"><Checkbox checked={remove.includes(index)}
          onCheckedChange={checked=>{mark(checked===true?[...remove,index]:remove.filter(i=>i!==index));confirm(false)}}/>Bỏ test này khi lưu</label>}</div>
        <CaseView task={task} index={index}/>
      </>}
      <details><summary>Thêm test</summary>
        <label className="field">Danh sách JSON<UiTextarea className="imp-code" rows={4} value={pairs} onChange={e=>{change(e.target.value);confirm(false)}}
          placeholder={'[{"input":"2 3\\n","output":"5\\n","sample":false}]'}/></label>
        <label className="field">Hoặc bổ sung ngay từ gói Polygon (ZIP ≤ 272 MiB)
          <UiInput type="file" accept=".zip" disabled={busy||dirty} onChange={e=>{
            const f=e.target.files?.[0]
            if(f){const data=new FormData();data.set('file',f);send('package',data)}
            e.target.value=''
          }}/></label>
      </details>
    </div>
    <div className="card stack">
      <div className="imp-top"><h2>Kiểm chứng</h2><div className="imp-filters"><UiNativeSelect inline aria-label="Ngôn ngữ lời giải" {...bind('language')}>
        <option value="PY3">Python 3</option>{cppCompilers.map(code=><option key={code} value={code}>{languageName(code)}</option>)}</UiNativeSelect></div></div>
      {[['reference','Lời giải chuẩn'],['alternate','Lời giải đối chiếu · '+(p.alternate_language==='CPP17'||p.language==='PY3'?'C++17':'Python 3')],['wrong','Lời giải sai để thử bộ test']].map(([k,name])=>
        <details key={k}><summary>{name}{p[k]?' · đã có mã':''}</summary>
          <UiTextarea aria-label={name} spellCheck={false} className="imp-code" rows={10} {...bind(k)}/></details>)}
      {admin&&task.provider==='vnoj'&&<details open={!task.counts.generated}>
        <summary>Sinh test bằng Python 3</summary>
        <p>Nhập lời giải chuẩn ở trên. Viết chương trình in 1–20 đầu vào theo đúng ràng buộc đề, cách nhau bằng một dòng chỉ chứa <code>---</code>. Tổng dữ liệu in ra và từng đáp án phải dưới 16 KiB.</p>
        <label className="field">Mã sinh đầu vào<UiTextarea className="imp-code" rows={6} spellCheck={false} {...bind('generator')}
          placeholder={'# Ví dụ cho đề nhận một số nguyên\nfor i,n in enumerate([1, 2, 10, 100]):\n    if i: print("---")\n    print(n)'}/></label>
        <p>Máy chấm chạy lời giải chuẩn để tạo đáp án và chấm lại cả bộ. Test tự sinh cũ sẽ được thay thế. Hãy kiểm tra từng đầu vào và dùng lời giải đối chiếu để phát hiện sai đáp án.</p>
        {p.scoring==='subtasks'&&<small>Chọn chấm theo trọng số trước khi sinh lại, rồi phân nhóm cho bộ test mới.</small>}
        <UiButton variant="outline" size="default" className="btn" disabled={busy||src.unsupported||!p.generator||!p.reference||p.scoring==='subtasks'} onClick={()=>submit('generate')}>Sinh test và chấm thử</UiButton>
      </details>}
      {v.verdict&&!dirty&&<div className={v.verdict==='AC'?'notice':'error'}>
        <b>{v.verdict==='AC'?'Đã kiểm chứng':v.verdict==='WEAK'?'Chưa bắt được lời giải sai':v.verdict}</b> · {dateTime(v.time)}
        {Object.entries(v.runs).map(([k,x]:[string,any])=><div key={k}>
          {k==='wrong'?'Mã sai':k==='alternate'?'Đối chiếu':'Mã chuẩn'} ({x.language}) · {x.verdict}
          {x.failed.length>0&&' · Test '+x.failed.join(', ')}{x.log&&<pre>{x.log}</pre>}</div>)}
      </div>}
      {error&&<div className="error">{error}</div>}
    </div>
    {v.verdict==='AC'&&!dirty&&task.state==='review'&&<div className="card stack imp-approve">
      <label className="imp-check"><Checkbox checked={confirmed} onCheckedChange={checked=>confirm(checked===true)}/>
        Tôi đã kiểm tra quyền sử dụng, nội dung tiếng Việt, công thức, giới hạn và bộ test.</label>
      <div className="row"><UiButton variant="outline" size="default" className="btn" disabled={!confirmed||busy} onClick={()=>send('approve',{confirmed})}>Duyệt và tạo bản nháp</UiButton>
        {admin&&<UiButton variant="default" size="default" className="btn primary" disabled={!confirmed||busy} onClick={()=>send('publish',{confirmed})}>Công khai trên KTDOJ</UiButton>}</div>
    </div>}
    <div className="card imp-top imp-bar">
      <UiButton variant="outline" size="default" className="btn" disabled={busy} onClick={()=>send('cancel')}>Hủy nhập</UiButton>
      <div className="row"><UiButton variant="outline" size="default" disabled={busy||!dirty} className="btn" onClick={()=>submit('save')}>Lưu thay đổi</UiButton>
        <UiButton variant="default" size="default" disabled={busy||src.unsupported} className="btn primary" onClick={()=>submit('verify')}>Lưu và chấm thử</UiButton></div>
    </div>
  </>
}

function Detail({id,list,reload,admin}:{id:number;list:List;reload:()=>void;admin:boolean}){
  const [poll,watch]=useState(true)
  const {data:t,error,reload:refresh}=useApi<Task>(base+'/'+id,poll?2500:0)
  useEffect(()=>{if(t)watch(active.includes(t.state))},[t?.state])
  const [busy,lock]=useState(false),[msg,note]=useState(''),[links,choose]=useState<string[]>([])
  const [html,file]=useState<File>()
  const [automatic,filterAuto]=useState(false)
  const [added,track]=useState<Info[]>([])
  async function send(action:string,body:any={}){
    if(!t||busy)return
    lock(true);note('')
    try{
      if(body instanceof FormData){body.set('updated',t.updated);body.set('action',action)}
      else body={...body,updated:t.updated,action}
      if(action==='html')body.html=await html?.text()
      await api(base+'/'+id,body)
      reload();refresh();note(action==='save'?'Đã lưu.':'')
    }catch(e){note((e as Error).message)}finally{lock(false)}
  }
  async function enqueue(){
    if(!t||!links.length)return
    lock(true)
    try{
      const res=await api(base,{urls:links,ai:t.ai})
      track(res.results.filter((r:Info)=>r.id))
      if(res.results.length===1&&res.results[0].id){go('imports/'+res.results[0].id);return}
      const n=res.results.filter((r:any)=>r.state==='queued').length
      note('Đã thêm '+n+' bài. Bỏ qua '+(links.length-n)+' URL trùng hoặc không hợp lệ.')
      choose([]);reload()
    }catch(e){note((e as Error).message)}finally{lock(false)}
  }
  if(!t)return <Pending error={error} retry={refresh} label="Đang tải chi tiết bài…"/>
  const rows=t.original.editorials
  const visible:string[]=(t.original.links||[]).filter((url:string)=>!automatic||rows?.[url]?.automatic)
  return <>
    <div className="imp-top"><a className="row" href="#/imports"><ArrowLeft size={16}/> Danh sách nhập</a>
      <a className="row" href={t.url} rel="noreferrer" target="_blank">{label(t)} <ArrowUpRight size={16}/></a></div>
    <div className="imp-top"><h1>{t.title||label(t)}</h1>{status(t)}</div>
    <ProgressInfo value={t.progress} detail/>
    {t.ai_model&&<small>Model của lần nhập này · {t.ai_model}</small>}
    {t.ai_retry_at&&<div className="notice" role="status">{retryMessage(t)}</div>}
    {!!t.ai_calls&&active.includes(t.state)&&<small>Đã gửi {t.ai_calls}/4 yêu cầu · {t.ai_resume?'Sinh test':'Viết lời giải'}</small>}
    {admin&&t.progress?.stage&&!active.includes(t.state)&&<PrivateReport key={t.id} task={t}/>}
    {t.error&&<div className="error" role="alert">{t.error}</div>}
    {t.public_code?<UiButton asChild variant="default"><a className="btn primary" href={'#/problem/'+t.public_code}>Xem bài trên KTDOJ</a></UiButton>:
      t.problem&&<UiButton asChild variant="default"><a className="btn primary" href={'#/manage/problems.problem/'+t.problem}>Mở bài #{t.problem} trong quản trị</a></UiButton>}
    {active.includes(t.state)&&<div><UiButton variant="outline" size="default" disabled={busy} className="btn" onClick={()=>send('cancel')}>Hủy tác vụ</UiButton></div>}
    {['failed','cancelled'].includes(t.state)&&<div className="card stack">
      <div><UiButton variant="default" size="default" className="btn primary" disabled={busy} onClick={()=>send('retry')}><RefreshCw size={16}/>Thử lại</UiButton></div>
      {!t.payload.title&&<><label className="field">Bản HTML có quyền sử dụng<UiInput type="file" accept=".html,.htm" onChange={e=>file(e.target.files?.[0])}/></label>
        <div><UiButton variant="outline" size="default" className="btn" disabled={busy||!html} onClick={()=>send('html')}>Đọc HTML</UiButton></div></>}
    </div>}
    {t.state==='links'&&<div className="card stack">
      {rows&&<><div className="imp-top"><h2>Bài có lời giải trên VNOJ</h2><VnojPages page={t.original.page} more={t.original.more}/></div>
        <label className="imp-check"><Checkbox checked={automatic} onCheckedChange={checked=>{filterAuto(checked===true);choose([])}}/>Chỉ hiện bài có sẵn bộ sinh test KTDOJ</label></>}
      <div className="imp-top"><b>{visible.length} bài</b><UiButton variant="outline" size="default" className="btn" onClick={()=>choose(links.length?[]:visible.slice(0,50))}>{links.length?'Bỏ chọn':'Chọn tối đa 50 bài đầu'}</UiButton></div>
      <div className="imp-scroll">{visible.map(url=><div className="imp-top imp-case" key={url}><label className="imp-check">
        <Checkbox checked={links.includes(url)} disabled={links.length>=50&&!links.includes(url)}
          onCheckedChange={checked=>choose(checked===true?[...links,url]:links.filter(u=>u!==url))}/>
        {rows?<span>{rows[url].title} · <small>{url.split('/').pop()}</small></span>:url}</label>
        {rows&&<div className="row"><small>{rows[url].automatic?'Tự sinh và chấm':'Cần bổ sung bộ sinh'}</small>
          <a href={url+'/editorial'} target="_blank" rel="noreferrer">✓ Lời giải</a></div>}</div>)}</div>
      <div className="row"><UiButton variant="default" size="default" className="btn primary" disabled={busy||!links.length} onClick={enqueue}>Nhập {links.length} bài</UiButton>
        <UiButton variant="outline" size="default" className="btn" disabled={busy} onClick={()=>{choose([]);send('retry')}}>Tải lại danh sách</UiButton></div>
      {added.map(r=><a key={r.id} href={'#/imports/'+r.id}>{r.url} · {states[r.state]}</a>)}
    </div>}
    {['review','duplicate'].includes(t.state)&&<Review admin={admin} key={t.updated} task={t} list={list} busy={busy} send={send}/>}
    {msg&&<div className="notice" role="status">{msg}</div>}
  </>
}

export default function Imports({user,requireLogin,parts}:PageProps){
  const [page,move]=useState(1),[q,search]=useState(''),[filter,select]=useState('')
  const [urls,edit]=useState(''),[ai,enable]=useState(false),[busy,lock]=useState(false),[msg,note]=useState('')
  const [results,set]=useState<any[]>([])
  const [batch,setBatch]=useState('')
  const [ids,pick]=useState<number[]>([])
  const [batchMsg,report]=useState('')
  const [batchVersion,bump]=useState(0)
  async function runSelected(){
    if(!ids.length||busy)return
    lock(true);report('')
    try{
      const job=await api(base+'/crawls',{automatic:true,ids})
      pick([]);filterBatch(job.id);bump(n=>n+1)
      report('Đã xếp hàng '+(ids.length-job.skipped)+' bài. Bỏ qua '+job.skipped+' bài.')
    }catch(e){report((e as Error).message)}finally{lock(false)}
  }
  function filterBatch(value:string){
    setBatch(value);move(1);select('');search('');reload()
  }
  const ok=user?.staff&&user.permissions.includes('problems.add_problem')
  const id=Number(parts[1])
  const {data:list,error,reload}=useApi<List>(ok?base+'?page='+page+'&state='+filter+'&batch='+batch+'&q='+encodeURIComponent(q):null,id?0:3500)
  async function submit(){
    lock(true);note('');set([])
    try{
      const res=await api(base,{urls:urls.trim().split(/\s+/),ai})
      const skipped=res.results.filter((r:any)=>r.state!=='queued')
      set(skipped);note('Đã xếp hàng '+(res.results.length-skipped.length)+' bài.')
      edit(skipped.filter((x:any)=>x.state==='invalid').map((x:any)=>x.url).join('\n'))
      filterBatch('')
    }catch(e){note((e as Error).message)}finally{lock(false)}
  }
  if(!user)return <SignInPrompt title="Nhập đề và sinh test" login={requireLogin}>Đăng nhập bằng tài khoản được cấp quyền biên soạn đề để xem danh sách bài.</SignInPrompt>
  if(!ok)return <div className="error" role="alert">Cần quyền biên soạn đề.</div>
  if(id&&!list)return <Pending error={error} retry={reload} label="Đang tải danh sách bài…"/>
  if(id&&list)return <div className="imports stack"><Detail admin={user.admin} id={id} list={list} reload={reload}/></div>
  return <div className="imports stack">
    <div className="page-head"><h1>Nhập đề và sinh test</h1>
      <div className="row">
        <UiButton variant="outline" size="default" className="btn" onClick={()=>document.getElementById('import-queue')?.focus()}>Đến danh sách bài</UiButton>
        <UiButton asChild variant="outline"><a className="btn" href="#/manage">Quản trị</a></UiButton>
      </div>
    </div>
    {user.admin&&list?.ai_settings&&<ImportAISettings settings={list.ai_settings} reload={reload}/>}
    {!user.admin&&list?.ai_notice&&<div className="notice">{list.ai_notice}</div>}
    {user.admin&&<ImportCrawl key={batchVersion} aiReady={!!list?.ai_ready} aiNotice={list?.auto_notice||list?.ai_notice} sources={list?.auto_sources??[]} batch={batch} select={filterBatch}>
      <VnojPages/>
    </ImportCrawl>}
    <details className="card" open={!user.admin||undefined}>
      <summary>Nhập URL để duyệt thủ công</summary>
      <label className="field">URL bài, cuộc thi hoặc danh sách · tối đa 50
        <UiTextarea rows={4} value={urls} onChange={e=>edit(e.target.value)} placeholder={'https://oj.vnoi.info/problem/vsteps\nhttps://cses.fi/problemset/task/1068/\nhttps://codeforces.com/problemset/problem/4/A'}/></label>
      <small>VNOJ · Codeforces · CSES · Library Checker · ICPC Nhật Bản</small>
      <div className="imp-top"><label className="imp-check"><Checkbox disabled={!list?.ai_ready} checked={ai} onCheckedChange={checked=>enable(checked===true)}/>Gửi đề cho AI dịch, sinh lời giải và test</label>
        <UiButton variant="default" size="default" className="btn primary" disabled={!urls.trim()||busy} onClick={submit}>{busy?'Đang gửi…':'Thêm vào hàng đợi'}</UiButton></div>
      {msg&&<div className="notice" role="status">{msg}</div>}
      {results.map((x,i)=><small key={i}>{x.error||states[x.state]} · {x.id?<a href={'#/imports/'+x.id}>{x.url}</a>:x.url}</small>)}
    </details>
    {batch&&<div className="imp-top"><b>Đang lọc theo đợt {batch.slice(0,6)}</b><UiButton variant="link" size="default" className="link" onClick={()=>filterBatch('')}>Bỏ lọc đợt</UiButton></div>}
    <div className="imp-top">
      <h2 id="import-queue" tabIndex={-1}>Danh sách bài</h2>
      {list&&<small role="status">{list.count} mục · Trang {page}</small>}
    </div>
    <div className="imp-filters"><UiInput type="search" aria-label="Tìm bài" placeholder="Tìm theo tên hoặc URL" value={q} onChange={e=>{search(e.target.value);move(1)}}/>
      <UiNativeSelect inline aria-label="Trạng thái" value={filter} onChange={e=>{select(e.target.value);move(1)}}><option value="">Mọi trạng thái</option>
        {Object.entries(states).filter(([k])=>k!=='invalid').map(([k,s])=><option key={k} value={k}>{s}</option>)}</UiNativeSelect>
      <UiButton variant="outline" size="default" className="btn" onClick={reload} aria-label="Làm mới"><RefreshCw size={16}/></UiButton></div>
    {(error||!list)&&<Pending error={error} retry={reload} label="Đang tải danh sách bài…"/>}
    {user.admin&&list&&<div className="imp-top">
      <div className="row">
        <UiButton variant="link" size="default" className="link" onClick={()=>pick(list.items.filter(t=>t.selectable).map(t=>t.id))}>Chọn bài chờ duyệt trên trang</UiButton>
        {ids.length>0&&<UiButton variant="link" size="default" className="link" onClick={()=>pick([])}>Bỏ chọn</UiButton>}
      </div>
      {ids.length>0&&<small>Tối đa {ids.length*4} yêu cầu AI, có thể phát sinh phí.</small>}
      <UiButton variant="outline" size="default" className="btn" disabled={busy||!ids.length||!list.ai_ready||!!list.auto_notice||!list.auto_sources?.length} onClick={runSelected}>Xử lý tự động bài đã chọn ({ids.length})</UiButton>
    </div>}
    {batchMsg&&<div className="notice" role="status">{batchMsg}</div>}
    {list&&<><div className="card imp-list">
      {list.items.map(t=><div className="imp-choice" key={t.id} data-selected={ids.includes(t.id)}>
        {user.admin&&t.selectable&&<Checkbox aria-label={'Chọn '+(t.title||label(t))} checked={ids.includes(t.id)}
          disabled={busy||(!ids.includes(t.id)&&ids.length>=50)}
          onCheckedChange={checked=>pick(checked===true?[...ids,t.id]:ids.filter(i=>i!==t.id))}/>}
        <a className="imp-entry" href={'#/imports/'+t.id}>
        <div><b>{t.title||label(t)}</b><small>{t.title&&label(t)+' · '}{dateTime(t.updated)}</small>{t.error&&<small className="imp-failure">{t.error}</small>}
          {t.ai_retry_at?<small>{retryMessage(t)}</small>:t.ai_resume&&t.state==='review'&&<small>Đã lưu lời giải · Có thể sinh tiếp test</small>}</div>
        {status(t)}<span>{Object.values(t.counts).reduce((a,b)=>a+b,0)} test</span><b>{t.verdict||'—'}</b>
        <ProgressInfo value={t.progress}/>
        </a>
        {t.code&&<a className="link" href={'#/problem/'+t.code}>Xem bài</a>}
      </div>)}
      {!list.items.length&&<div className="empty" role="status">Chưa có bài.
        {(q||filter||batch)&&<UiButton variant="link" size="default" className="link" onClick={()=>filterBatch('')}>Xóa bộ lọc</UiButton>}
      </div>}
    </div><div className="imp-top"><span>{list.count} mục</span><div className="row">
      <UiButton variant="outline" size="default" className="btn" disabled={page===1} onClick={()=>move(page-1)}>Trước</UiButton>{page}
      <UiButton variant="outline" size="default" className="btn" disabled={page*50>=list.count} onClick={()=>move(page+1)}>Sau</UiButton>
    </div></div></>}
  </div>
}
