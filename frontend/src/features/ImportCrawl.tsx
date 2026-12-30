import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Progress } from '@/components/ui/progress'
import { Checkbox } from '@/components/ui/checkbox'
import {Button as UiButton} from '@/components/ui/button'
import {Input as UiInput} from '@/components/ui/input'
import {Textarea as UiTextarea} from '@/components/ui/textarea'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import {ask} from '@/components/Confirm'
import { useState, type FormEvent, type ReactNode } from 'react'
import { DownloadCloud, Bot, CircleStop, Play, Settings2 } from 'lucide-react'
import { api, useApi, dateTime } from '../api/client'

const path='manage/imports/crawls'
type Job={
  id:string; start:number; pages:number; limit:number; scanned:number; skipped:number
  state:string; created:string; error:string; total:number; active:number
  counts:Record<string,number>; ai:boolean; editorials:boolean; automatic:boolean; mode:string
}
type Props={aiReady:boolean; aiNotice?:string; batch:string; select:(id:string)=>void; children:ReactNode; sources:string[]}

export default function ImportCrawl({aiReady,aiNotice,batch,select,children,sources}:Props){
  const {data,error,reload}=useApi<{jobs:Job[]}>(path,3500)
  const [busy,lock]=useState(false),[notice,note]=useState(''),[problem,warn]=useState('')
  const [ai,enable]=useState(false)
  const [mode,changeMode]=useState<'scan'|'urls'>('scan')
  const [urls,edit]=useState('')
  const [limit,setLimit]=useState(10)
  const targets=urls.trim().split(/\s+/).filter(Boolean)
  const canAuto=aiReady&&!aiNotice&&(mode==='scan'?sources.includes('vnoj'):sources.length>0&&targets.length>0&&targets.length<=50)
  const jobs=data?.jobs??[]
  const job=jobs.find(j=>j.id===batch)??(!batch?jobs[0]:undefined)
  const scanning=job&&['queued','scanning'].includes(job.state)
  async function start(e:FormEvent<HTMLFormElement>){
    e.preventDefault()
    const form=new FormData(e.currentTarget)
    const automatic=(e.nativeEvent as SubmitEvent).submitter?.getAttribute('name')==='automatic'
    if(busy||(!automatic&&mode==='urls')||(automatic&&!canAuto))return
    lock(true);warn('');note('')
    try{
      const res=await api(path,mode==='urls'?{automatic,urls:targets}:{automatic,start:Number(form.get('start')),pages:Number(form.get('pages')),
        limit:Number(form.get('limit')),editorials:form.has('editorials'),ai:ai&&aiReady})
      select(res.id);reload()
      const skipped=res.results?.filter((r:{state:string})=>r.state!=='queued')??[]
      edit(skipped.map((r:{url:string})=>r.url).join('\n'))
      note('Đã xếp hàng. Bạn có thể rời trang.'+(skipped.length?' Đã giữ lại '+skipped.length+' URL trùng, không hợp lệ hoặc ngoài phạm vi.':''))
    }catch(e){warn((e as Error).message)}finally{lock(false)}
  }
  async function act(action:'cancel'|'ai'){
    if(!job)return
    if(!await ask(action==='cancel'?'Dừng lấy đề và hủy các tác vụ chưa hoàn thành trong đợt này?':
      'Gửi các đề chờ duyệt chưa xử lý trong đợt này cho dịch vụ AI? Có thể phát sinh phí.'))return
    lock(true);warn('');note('')
    try{
      const res=await api(path+'/'+job.id,{action})
      note(action==='cancel'?'Đã dừng đợt nhập.':'Đã đưa '+res.count+' bài vào hàng đợi AI.')
      select(job.id);reload()
    }catch(e){warn((e as Error).message)}finally{lock(false)}
  }
  return <section className="card stack imp-approve">
    <div className="imp-top"><h2>Nhập đề tự động</h2>
      <UiButton asChild variant="outline"><a className="btn" href="#/manage/administration.autosource"><Settings2 size={16}/>Cấu hình nguồn</a></UiButton>
    </div>
    <Tabs className="stack" value={mode} onValueChange={value=>changeMode(value==='scan'?'scan':'urls')}>
      <div className="imp-top">
        <TabsList aria-label="Nguồn nhập đề">
          <TabsTrigger value="scan">Quét VNOJ</TabsTrigger>
          <TabsTrigger value="urls">Dán URL bài</TabsTrigger>
        </TabsList>
        {mode==='scan'&&children}
      </div>
      <TabsContent value={mode} asChild>
        <form className="stack" onSubmit={start} onKeyDown={e=>{
          if(e.key==='Enter'&&e.target instanceof HTMLInputElement)e.preventDefault()
        }}>
          {mode==='scan'?<>
          <div className="imp-grid imp-meta">
            <label className="field">Trang bắt đầu<UiInput name="start" type="number" min={1} max={10000} defaultValue={1} required/></label>
            <label className="field">Số trang (1–20)<UiInput name="pages" type="number" min={1} max={20} defaultValue={1} required/></label>
            <label className="field">Bài mới tối đa (1–250)<UiInput name="limit" type="number" min={1} max={250} value={limit||''} onChange={e=>setLimit(Number(e.target.value))} required/></label>
          </div>
          <div className="stack">
            <label className="imp-check"><Checkbox name="editorials" defaultChecked/>Chỉ lấy bài có dấu xanh ở cột Lời giải</label>
          </div>
          </>:<label className="field">URL bài tập · mỗi dòng một bài, tối đa 50
            <UiTextarea rows={4} value={urls} onChange={e=>edit(e.target.value)} placeholder="https://oj.vnoi.info/problem/vsteps"/>
            <small>VNOJ · Codeforces · CSES · Library Checker · ICPC Nhật Bản</small>
          </label>}
          <div className="imp-auto-summary">
            <div><b>Biên tập → Sinh test → Chấm đối chiếu → Công khai</b>
            <small>Chỉ đăng bài đạt kiểm chứng. Các bài còn lại chuyển sang chờ duyệt.</small>
            <small>Tối đa 4 yêu cầu AI mỗi bài · {(mode==='scan'?limit:targets.length)*4} yêu cầu mỗi đợt. Có thể phát sinh phí.</small></div>
            <UiButton variant="default" size="default" type="submit" name="automatic" className="btn primary" disabled={busy||!canAuto}><Play size={16}/>Nhập đề tự động</UiButton>
          </div>
          {(!aiReady||aiNotice)?<div className="notice">{aiNotice||'Cần cấu hình dịch vụ AI trước khi chạy tự động.'}</div>:
            (!sources.length||mode==='scan'&&!sources.includes('vnoj'))&&<div className="notice">Mở Cấu hình nguồn để cấp quyền nhập, gửi AI và công khai bài.</div>}
          {mode==='scan'&&<details><summary>Thu thập để duyệt thủ công</summary>
            <div className="imp-top">
              <label className="imp-check"><Checkbox checked={ai&&aiReady} disabled={!aiReady} onCheckedChange={checked=>enable(checked===true)}/>Gửi AI biên tập trước khi duyệt</label>
              <UiButton variant="outline" size="default" className="btn" disabled={busy}><DownloadCloud size={17}/>Chỉ thu thập</UiButton>
            </div>
          </details>}
        </form>
      </TabsContent>
    </Tabs>
    {(error||problem)&&<div className="error" role="alert">{problem||error}</div>}
    {notice&&<div className="notice" role="status">{notice}</div>}
    {job&&<div className="bubble stack">
      <div className="imp-top">
        <label className="field">Đợt gần đây
          <UiNativeSelect inline value={job.id} onChange={e=>{select(e.target.value);note('')}}>
            {jobs.map(j=><option key={j.id} value={j.id}>{dateTime(j.created)} · {j.mode==='selected'?'Bài đã chọn':j.mode==='urls'?'URL':'Trang '+j.start} · {j.id.slice(0,6)}</option>)}
          </UiNativeSelect>
        </label>
        <b>{job.state==='cancelled'?'Đã dừng':job.state==='failed'?'Lỗi lấy danh sách':scanning?'Đang lấy danh sách':job.active?'Đang xử lý đề':'Đã xử lý xong'}</b>
      </div>
      {job.total>0&&<Progress aria-label="Tiến độ xử lý" value={job.total-job.active} max={job.total}/>}
      <div className="row">{job.mode==='scan'&&<span>Đã quét {job.scanned}/{job.pages} trang</span>}
        <span>{job.total}/{job.limit} bài</span><span>Bỏ qua {job.skipped}</span>
        <b>Đã đăng {job.counts.published??0}</b>
        <span>Đang xử lý {job.active}</span><span>Chờ duyệt {job.counts.review??0}</span>
        <span>Lỗi {job.counts.failed??0}</span></div>
      {job.error&&<div className="error">{job.error}</div>}
      <div className="row">
        <UiButton variant="outline" size="default" className="btn" onClick={()=>select(batch===job.id?'':job.id)}>{batch===job.id?'Xem mọi đợt':'Xem bài trong đợt'}</UiButton>
        {(scanning||job.active>0)?<UiButton variant="outline" size="default" className="btn" disabled={busy} onClick={()=>act('cancel')}><CircleStop size={16}/>Dừng đợt</UiButton>:
          !job.automatic&&aiReady&&!!job.counts.review&&<UiButton variant="outline" size="default" className="btn" disabled={busy} onClick={()=>act('ai')}><Bot size={16}/>Gửi bài chưa xử lý cho AI</UiButton>}
      </div>
    </div>}
  </section>
}
