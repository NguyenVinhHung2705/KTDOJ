import { useEffect, useState } from 'react'
import { ArrowLeft, ArrowUpRight, RefreshCw } from 'lucide-react'
import { api, useApi, dateTime, type PageProps } from '../api/client'
import MathText from './MathText'
import './Imports.css'

const base='manage/imports'
const states:Record<string,string>={queued:'Đang chờ',downloading:'Đang tải',translating:'Đang dịch',
  generating:'Đang sinh test',pending:'Chờ chấm',verifying:'Đang chấm',review:'Chờ duyệt',
  links:'Chọn bài',failed:'Lỗi',duplicate:'Trùng',cancelled:'Đã hủy',draft:'Đã tạo nháp',invalid:'URL sai'}
const sources:Record<string,string>={cf:'Codeforces',vnoj:'VNOJ',cses:'CSES',yosupo:'Library Checker',icpc:'ICPC Nhật Bản'}
const origins:Record<string,string>={sample:'Ví dụ gốc',generated:'Tự sinh',official:'Chính thức',manual:'Thủ công'}
const active=['queued','downloading','translating','generating','pending','verifying']
type Info={id:number;url:string;provider:string;external_id:string;state:string;title:string;updated:string;
  counts:Record<string,number>;verdict:string;error:string;problem?:number}
type List={items:Info[];count:number;topics:{id:number;name:string}[];algorithms:{slug:string;title:string}[]}
type Pair={input?:string;output?:string;origin:string;sample:boolean;size:number}
type Task=Info & {payload:Record<string,string|number>;original:any;tests:Pair[];verification:any;ai:boolean}
const fields=[['statement','Đề bài'],['input_format','Dữ liệu vào'],['output_format','Dữ liệu ra']]
const label=(t:Info)=>sources[t.provider]+' · '+t.external_id
const status=(t:Info)=><span className={'badge '+(t.state==='failed'||t.state==='duplicate'?'level2':t.verdict==='AC'?'level0':'')}>{states[t.state]}</span>

function Preview({value}:{value:any}) {
  return <div className="stack"><h3>{value.title}</h3>
    {fields.map(([k,name])=><div key={k}>{k!=='statement'&&<b>{name}</b>}
      <div className="prose"><MathText text={value[k]||''}/></div></div>)}
  </div>
}

function CaseView({task,index}:{task:Task;index:number}){
  const t=task.tests[index]
  const {data,error}=useApi<Pair>(t.input==null?base+'/'+task.id+'/tests/'+index:null)
  const pair=t.input==null?data:t
  if(!pair)return <div>{error||'Đang tải…'}</div>
  return <div className="imp-grid">{(['input','output'] as const).map(k=><div className="bubble" key={k}>
    <b>{k==='input'?'Input':'Output'}</b><pre>{pair[k]}</pre></div>)}</div>
}

function Review({task,list,send,busy}:{task:Task;list:List;send:(action:string,data?:any)=>void;busy:boolean}){
  const [p,set]=useState(task.payload)
  const [remove,mark]=useState<number[]>([]),[pairs,change]=useState(''),[error,warn]=useState('')
  const [index,show]=useState(0),[confirmed,confirm]=useState(false),[tab,select]=useState('edit')
  const v=task.verification,src=task.original
  const dirty=JSON.stringify(p)!==JSON.stringify(task.payload)||!!pairs.trim()||remove.length>0
  const bind=(k:string,num=false)=>({value:p[k]??'',onChange:(e:{target:{value:string}})=>{
    set({...p,[k]:num?Number(e.target.value):e.target.value});confirm(false)
  }})
  function submit(action:string){
    try{
      const extra=pairs.trim()?JSON.parse(pairs):[]
      if(!Array.isArray(extra))throw Error()
      warn('');send(action,{payload:p,remove,extra})
    }catch{warn('Kiểm tra lại mảng JSON chứa các test mới.')}
  }
  return <>
    {src.judge_data&&<a href={src.judge_data} target="_blank" rel="noreferrer">Nguồn test chính thức</a>}
    {src.translation==='AI'&&<div className="notice">Bản dịch do AI đề xuất. Đối chiếu với đề gốc trước khi duyệt.</div>}
    {src.warnings?.map((w:string,i:number)=><div className="notice" key={i}>{w}</div>)}
    <div className="card stack">
      <div className="imp-top"><h2>Thông tin bài</h2><small>Gốc · {src.seconds}s · {src.memory} MiB{src.via==='html'?' · HTML tải lên':''}</small></div>
      <div className="imp-grid imp-meta">
        <label className="field">Mã bài<input {...bind('code')} maxLength={50}/></label>
        <label className="field">Chủ đề<select {...bind('topic_id',true)}><option value={0}>Chọn chủ đề</option>
          {list.topics.map(t=><option key={t.id} value={t.id}>{t.name}</option>)}</select></label>
        <label className="field">Độ khó<select {...bind('difficulty')}>{['Dễ','Trung bình','Khó'].map(t=><option key={t}>{t}</option>)}</select></label>
        <label className="field">Thời gian (1–3 giây)<input type="number" min="1" max="3" {...bind('seconds',true)}/></label>
        <label className="field">Bộ nhớ (32–256 MiB)<input type="number" min="32" max="256" {...bind('memory',true)}/></label>
        <label className="field">Trực quan hóa<select {...bind('algorithm')}><option value="">Chưa liên kết</option>
          {list.algorithms.map(a=><option key={a.slug} value={a.slug}>{a.title}</option>)}</select></label>
        {Object.entries({author:'Tác giả',license:'Giấy phép',tags:'Thẻ'}).map(([k,name])=>
          <label key={k} className="field">{name}<input {...bind(k)}/></label>)}
      </div>
    </div>
    <div className="card stack">
      <div className="imp-top"><h2>Bản tiếng Việt</h2><div className="row">
        {Object.entries({edit:'Soạn thảo',compare:'Đối chiếu',preview:'Xem trước'}).map(([k,name])=>
          <button key={k} className={'btn '+(tab===k?'primary':'')} onClick={()=>select(k)}>{name}</button>)}</div></div>
      <div className={tab==='compare'?'imp-grid':''}>
        {tab==='compare'&&<Preview value={src}/>}
        {tab==='preview'?<Preview value={p}/>:<div className="stack">
          <label className="field">Tên bài<input {...bind('title')} maxLength={180}/></label>
          {fields.map(([k,name])=><label key={k} className="field">{name}<textarea {...bind(k)} rows={k==='statement'?8:3}/></label>)}
        </div>}
      </div>
    </div>
    <div className="card stack">
      <div className="imp-top"><h2>Bộ test ({task.tests.length}/100)</h2>
        <small>{Object.entries(task.counts).map(([k,n])=>origins[k]+' '+n).join(' · ')} {src.generator&&' · '+src.generator}</small></div>
      {task.tests.length>0&&<>
        <div className="imp-filters"><select aria-label="Chọn test" value={index} onChange={e=>show(+e.target.value)}>
          {task.tests.map((t,i)=><option value={i} key={i}>#{i+1} · {origins[t.origin]}{t.sample?' · mẫu':''} · {t.size} B{remove.includes(i)?' · sẽ bỏ':''}</option>)}
        </select>
        {task.tests[index].origin!=='official'&&<label className="imp-check"><input type="checkbox" checked={remove.includes(index)}
          onChange={e=>{mark(e.target.checked?[...remove,index]:remove.filter(i=>i!==index));confirm(false)}}/>Bỏ test này khi lưu</label>}</div>
        <CaseView task={task} index={index}/>
      </>}
      <details><summary>Thêm test</summary>
        <label className="field">Danh sách JSON<textarea className="imp-code" rows={4} value={pairs} onChange={e=>{change(e.target.value);confirm(false)}}
          placeholder={'[{"input":"2 3\\n","output":"5\\n","sample":false}]'}/></label>
        <label className="field">Hoặc bổ sung ngay từ gói Polygon (ZIP ≤ 272 MiB)
          <input type="file" accept=".zip" disabled={busy||dirty} onChange={e=>{
            const f=e.target.files?.[0]
            if(f){const data=new FormData();data.set('file',f);send('package',data)}
            e.target.value=''
          }}/></label>
      </details>
    </div>
    <div className="card stack">
      <div className="imp-top"><h2>Kiểm chứng</h2><div className="imp-filters"><select aria-label="Ngôn ngữ lời giải" {...bind('language')}>
        <option value="PY3">Python 3</option><option value="CPP17">C++17</option></select></div></div>
      {[['reference','Lời giải chuẩn'],['alternate','Lời giải đối chiếu · '+(p.language==='PY3'?'C++17':'Python 3')],['wrong','Lời giải sai để thử bộ test']].map(([k,name])=>
        <details key={k}><summary>{name}{p[k]?' · đã có mã':''}</summary>
          <textarea aria-label={name} spellCheck={false} className="imp-code" rows={10} {...bind(k)}/></details>)}
      {v.verdict&&!dirty&&<div className={v.verdict==='AC'?'notice':'error'}>
        <b>{v.verdict==='AC'?'Đã kiểm chứng':v.verdict==='WEAK'?'Chưa bắt được lời giải sai':v.verdict}</b> · {dateTime(v.time)}
        {Object.entries(v.runs).map(([k,x]:[string,any])=><div key={k}>
          {k==='wrong'?'Mã sai':k==='alternate'?'Đối chiếu':'Mã chuẩn'} ({x.language}) · {x.verdict}
          {x.failed.length>0&&' · Test '+x.failed.join(', ')}{x.log&&<pre>{x.log}</pre>}</div>)}
      </div>}
      {error&&<div className="error">{error}</div>}
    </div>
    {v.verdict==='AC'&&!dirty&&task.state==='review'&&<div className="card stack imp-approve">
      <label className="imp-check"><input type="checkbox" checked={confirmed} onChange={e=>confirm(e.target.checked)}/>
        Tôi đã kiểm tra quyền sử dụng, nội dung tiếng Việt, công thức, giới hạn và bộ test.</label>
      <div><button className="btn primary" disabled={!confirmed||busy} onClick={()=>send('approve',{confirmed})}>Duyệt và tạo bản nháp</button></div>
    </div>}
    <div className="card imp-top imp-bar">
      <button className="btn" disabled={busy} onClick={()=>send('cancel')}>Hủy nhập</button>
      <div className="row"><button disabled={busy||!dirty} className="btn" onClick={()=>submit('save')}>Lưu thay đổi</button>
        <button disabled={busy||src.unsupported} className="btn primary" onClick={()=>submit('verify')}>Lưu và chấm thử</button></div>
    </div>
  </>
}

function Detail({id,list,reload}:{id:number;list:List;reload:()=>void}){
  const [poll,watch]=useState(true)
  const {data:t,error,reload:refresh}=useApi<Task>(base+'/'+id,poll?2500:0)
  useEffect(()=>{if(t)watch(active.includes(t.state))},[t?.state])
  const [busy,lock]=useState(false),[msg,note]=useState(''),[links,choose]=useState<string[]>([])
  const [html,file]=useState<File>()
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
      const n=res.results.filter((r:any)=>r.state==='queued').length
      note('Đã thêm '+n+' bài. Bỏ qua '+(links.length-n)+' URL trùng hoặc không hợp lệ.')
      choose([]);reload()
    }catch(e){note((e as Error).message)}finally{lock(false)}
  }
  if(!t)return <div className="notice">{error||'Đang tải…'}</div>
  return <>
    <div className="imp-top"><a className="row" href="#/imports"><ArrowLeft size={16}/> Danh sách nhập</a>
      <a className="row" href={t.url} rel="noreferrer" target="_blank">{label(t)} <ArrowUpRight size={16}/></a></div>
    <div className="imp-top"><h1>{t.title||label(t)}</h1>{status(t)}</div>
    {t.error&&<div className="error">{t.error}</div>}
    {t.problem&&<a className="btn primary" href={'/admin/problems/problem/'+t.problem+'/change/'}>Mở bản nháp #{t.problem}</a>}
    {active.includes(t.state)&&<div><button disabled={busy} className="btn" onClick={()=>send('cancel')}>Hủy tác vụ</button></div>}
    {['failed','cancelled'].includes(t.state)&&<div className="card stack">
      <div><button className="btn primary" disabled={busy} onClick={()=>send('retry')}><RefreshCw size={16}/>Thử lại</button></div>
      {!t.payload.title&&<><label className="field">Bản HTML có quyền sử dụng<input type="file" accept=".html,.htm" onChange={e=>file(e.target.files?.[0])}/></label>
        <div><button className="btn" disabled={busy||!html} onClick={()=>send('html')}>Đọc HTML</button></div></>}
    </div>}
    {t.state==='links'&&<div className="card stack">
      <div className="imp-top"><b>{t.original.links.length} bài</b><button className="btn" onClick={()=>choose(links.length?[]:t.original.links.slice(0,50))}>{links.length?'Bỏ chọn':'Chọn tối đa 50 bài đầu'}</button></div>
      <div className="imp-scroll">{t.original.links.map((url:string)=><label key={url} className="imp-check imp-case">
        <input type="checkbox" checked={links.includes(url)} disabled={links.length>=50&&!links.includes(url)}
          onChange={e=>choose(e.target.checked?[...links,url]:links.filter(u=>u!==url))}/>{url}</label>)}</div>
      <div className="row"><button className="btn primary" disabled={busy||!links.length} onClick={enqueue}>Nhập {links.length} bài</button>
        <button className="btn" disabled={busy} onClick={()=>send('retry')}>Tải lại danh sách</button></div>
    </div>}
    {['review','duplicate'].includes(t.state)&&<Review key={t.updated} task={t} list={list} busy={busy} send={send}/>}
    {msg&&<div className="notice" role="status">{msg}</div>}
  </>
}

export default function Imports({user,requireLogin,parts}:PageProps){
  const [page,move]=useState(1),[q,search]=useState(''),[filter,select]=useState('')
  const [urls,edit]=useState(''),[ai,enable]=useState(false),[busy,lock]=useState(false),[msg,note]=useState('')
  const [results,set]=useState<any[]>([])
  const ok=user?.staff&&user.permissions.includes('problems.add_problem')
  const id=Number(parts[1])
  const {data:list,error,reload}=useApi<List>(ok?base+'?page='+page+'&state='+filter+'&q='+encodeURIComponent(q):null,id?0:3500)
  async function submit(){
    lock(true);note('');set([])
    try{
      const res=await api(base,{urls:urls.trim().split(/\s+/),ai})
      const skipped=res.results.filter((r:any)=>r.state!=='queued')
      set(skipped);note('Đã xếp hàng '+(res.results.length-skipped.length)+' bài.')
      edit(skipped.filter((x:any)=>x.state==='invalid').map((x:any)=>x.url).join('\n'))
      move(1);select('');search('');reload()
    }catch(e){note((e as Error).message)}finally{lock(false)}
  }
  if(!user)return <button className="btn primary" onClick={requireLogin}>Đăng nhập để tiếp tục</button>
  if(!ok)return <div className="error">Cần quyền biên soạn đề.</div>
  if(id&&!list)return <div className="notice">{error||'Đang tải…'}</div>
  if(id&&list)return <div className="imports stack"><Detail id={id} list={list} reload={reload}/></div>
  return <div className="imports stack">
    <div className="page-head"><h1>Nhập đề từ URL</h1><a className="btn" href="#/manage">Quản trị</a></div>
    <div className="card stack">
      <label className="field">URL bài, cuộc thi hoặc danh sách · tối đa 50
        <textarea rows={4} value={urls} onChange={e=>edit(e.target.value)} placeholder={'https://oj.vnoi.info/problem/vsteps\nhttps://cses.fi/problemset/task/1068/\nhttps://codeforces.com/problemset/problem/4/A'}/></label>
      <small>VNOJ · Codeforces · CSES · Library Checker · ICPC Nhật Bản</small>
      <div className="imp-top"><label className="imp-check"><input type="checkbox" checked={ai} onChange={e=>enable(e.target.checked)}/>Gửi nội dung đề đến dịch vụ AI đã cấu hình để dịch và đề xuất test</label>
        <button className="btn primary" disabled={!urls.trim()||busy} onClick={submit}>{busy?'Đang gửi…':'Thêm vào hàng đợi'}</button></div>
      {msg&&<div className="notice" role="status">{msg}</div>}
      {results.map((x,i)=><small key={i}>{x.error||states[x.state]} · {x.id?<a href={'#/imports/'+x.id}>{x.url}</a>:x.url}</small>)}
    </div>
    <div className="imp-filters"><input type="search" aria-label="Tìm bài" placeholder="Tìm theo tên hoặc URL" value={q} onChange={e=>{search(e.target.value);move(1)}}/>
      <select aria-label="Trạng thái" value={filter} onChange={e=>{select(e.target.value);move(1)}}><option value="">Mọi trạng thái</option>
        {Object.entries(states).filter(([k])=>k!=='invalid').map(([k,s])=><option key={k} value={k}>{s}</option>)}</select>
      <button className="btn" onClick={reload} aria-label="Làm mới"><RefreshCw size={16}/></button></div>
    {error&&<div className="error">{error}</div>}
    {list&&<><div className="card imp-list">
      {list.items.map(t=><a className="imp-entry" key={t.id} href={'#/imports/'+t.id}>
        <div><b>{t.title||label(t)}</b><small>{t.title&&label(t)+' · '}{dateTime(t.updated)}</small>{t.error&&<small>{t.error}</small>}</div>
        {status(t)}<span>{Object.values(t.counts).reduce((a,b)=>a+b,0)} test</span><b>{t.verdict||'—'}</b>
      </a>)}
      {!list.items.length&&<div className="empty">Chưa có bài.</div>}
    </div><div className="imp-top"><span>{list.count} mục</span><div className="row">
      <button className="btn" disabled={page===1} onClick={()=>move(page-1)}>Trước</button>{page}
      <button className="btn" disabled={page*50>=list.count} onClick={()=>move(page+1)}>Sau</button>
    </div></div></>}
  </div>
}
