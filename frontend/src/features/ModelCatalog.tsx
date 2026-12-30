import { Checkbox } from '@/components/ui/checkbox'
import {Input as UiInput} from '@/components/ui/input'
import {Button as UiButton} from '@/components/ui/button'
import { useState, type FormEvent } from 'react'
import { ChevronDown, RefreshCw, ExternalLink } from 'lucide-react'
import { api, dateTime } from '../api/client'

type Model = {
  id:string; listed:boolean; tokens:number|null; result:string; checked:string|null; retry_at:string|null
  attempts:number; external:number; rpd:number|null; estimate:number|null
}
export type CatalogData={rows:Model[]; day:string; pending:boolean; checked:string|null; error:string}
type Props={catalog:CatalogData; revision:number; current:string; choose:(id:string)=>void; reload:()=>void; editing:boolean}
type Meter={model:string; day:string; revision:number; rpd:string; external:string}

// Verified against the Standard pricing table on 2026-12-27. This is not a billing check.
const free=new Set(['gemini-helium','gemini-4-hydrogen','gemini-3.8-flash','gemini-3.6-flash','gemini-3.5-flash-lite',
  'gemini-3.1-flash-lite','gemini-3-flash-preview','gemma-4-26b-a4b-it','gemma-4-31b-it'])
const paid=new Set(['gemini-4-carbon','gemini-4-neon','gemini-3.1-pro-preview'])
const routing:Record<string,string>={
  'gemini-4-argon':'Dự án mới bị từ chối. Dự án cũ chuyển sang Carbon trả phí.',
  'gemini-3.7-flash':'Chuyển sang 3.8 Flash',
  'gemini-3.5-flash':'Chuyển sang 3.6 Flash',
  'gemini-3.1-flash-lite-preview':'Đã ngừng. Dùng 3.1 Flash-Lite.',
  'gemini-2.5-pro':'Chuyển sang 3.8 Flash',
  'gemini-2.5-flash':'Chuyển sang 3.5 Flash-Lite',
  'gemini-2.5-flash-lite':'Cần có lịch sử dùng Gemini 2.5',
}
const results:Record<string,string>={ok:'Đã trả JSON',network:'Lỗi kết nối',invalid:'JSON không hợp lệ',
  '429':'Bị giới hạn (429)','403':'Bị từ chối (403)','401':'Lỗi khóa (401)','404':'Không tìm thấy (404)','503':'Dịch vụ tạm bận (503)'}
function waiting(m:Model){return m.retry_at && Date.parse(m.retry_at)>Date.now()}
export function selectable(m:Model){return !waiting(m)&&m.id!=='gemini-3.1-flash-lite-preview'}

export default function ModelCatalog({catalog:c,revision,current,choose,reload,editing}:Props){
  const [busy,lock]=useState(false),[error,warn]=useState(''),[query,search]=useState('')
  const [onlyFree,filter]=useState(false),[meter,edit]=useState<Meter|null>(null)
  const rows=c.rows.filter(m=>(!onlyFree||free.has(m.id))&&m.id.toLowerCase().includes(query.trim().toLowerCase()))
  async function send(body:object){
    lock(true);warn('')
    try{await api('manage/imports/ai-models',body);edit(null);reload()}
    catch(e){warn((e as Error).message);reload()}finally{lock(false)}
  }
  function save(e:FormEvent){
    e.preventDefault()
    if(meter)send({...meter,rpd:meter.rpd===''?null:Number(meter.rpd),external:Number(meter.external)})
  }
  return <details className="ai-catalog">
    <summary><ChevronDown size={16}/> Model sinh văn bản (Text-out)
      <small>{c.pending?'Đang chờ importer…':c.checked?c.rows.filter(m=>m.listed).length+' model · '+dateTime(c.checked):'Chưa đồng bộ'}</small>
    </summary>
    <div className="stack">
      <div className="imp-filters">
        <UiInput type="search" aria-label="Tìm model" placeholder="Tìm model…" value={query} onChange={e=>search(e.target.value)}/>
        <label className="imp-check"><Checkbox checked={onlyFree} onCheckedChange={checked=>filter(checked===true)}/>Có gói miễn phí</label>
        <UiButton variant="outline" size="default" className="btn" disabled={busy||c.pending||!!meter} onClick={()=>send({action:'refresh'})}>
          <RefreshCw size={15}/>{c.pending?'Đang chờ importer…':'Đồng bộ Gemini'}</UiButton>
        <a className="row" href="https://aistudio.google.com/rate-limit" target="_blank" rel="noreferrer">Hạn mức AI Studio <ExternalLink size={14}/></a>
      </div>
      {c.error&&!c.pending&&<div className="error">{c.error}{c.checked?' Đang hiển thị lần đồng bộ gần nhất.':''}</div>}
      <small>Đồng bộ chỉ đọc danh mục. Quyền gọi và hạn mức thực tế phụ thuộc dự án Google.
        {' '}<a href="https://ai.google.dev/gemini-api/docs/pricing" target="_blank" rel="noreferrer">Giá</a> và
        {' '}<a href="https://ai.google.dev/gemini-api/docs/deprecations" target="_blank" rel="noreferrer">chuyển hướng model</a> tham khảo ngày 27/12/2026.
        {' '}Dự án bật thanh toán vẫn có thể bị tính phí.</small>
      {meter&&<form className="bubble stack" onSubmit={save}>
        <b>Ước tính cho {meter.model}</b>
        <div className="imp-grid">
          <label className="field">Hạn mức mỗi ngày (RPD) từ AI Studio
            <UiInput type="number" min={0} max={1000000000} placeholder="Chưa biết" value={meter.rpd} onChange={e=>edit({...meter,rpd:e.target.value})}/></label>
          <label className="field">Lượt chưa được KTDOJ đếm trong ngày
            <UiInput type="number" min={0} max={1000000000} required value={meter.external} onChange={e=>edit({...meter,external:e.target.value})}/></label>
        </div>
        <small>Chỉ cộng lượt gọi trước khi bật bộ đếm hoặc từ ứng dụng khác. Số này về 0 lúc 00:00 giờ Thái Bình Dương. RPD được giữ lại và chỉ dùng để ước tính.</small>
        <div className="row"><UiButton variant="default" size="default" className="btn primary" disabled={busy}>Lưu ước tính</UiButton>
          <UiButton variant="outline" size="default" type="button" className="btn" disabled={busy} onClick={()=>{edit(null);warn('')}}>Hủy</UiButton></div>
      </form>}
      {error&&<div className="error" role="alert">{error}</div>}
      <div className="ai-models">
        {rows.map(m=><div className="ai-model" key={m.id}>
          <div><b>{m.id}</b>
            <small>{!m.listed&&c.checked?'Ngoài danh mục · ':''}{free.has(m.id)?'Có gói miễn phí':paid.has(m.id)?'Trả phí':'Chưa rõ giá'}
              {m.tokens?' · '+m.tokens.toLocaleString('vi-VN')+' token đầu ra':''}</small>
            {routing[m.id]&&<small className="ai-routing">{routing[m.id]}</small>}</div>
          <div className={m.result==='ok'?'ai-ok':m.result?'ai-warning':''}>
            {m.result?results[m.result]||'HTTP '+m.result:'Chưa thử'}
            <small>{waiting(m)?'Thử lại từ '+dateTime(m.retry_at!):m.checked?'Lần cuối '+dateTime(m.checked):'Chưa có phản hồi'}</small></div>
          <div><b>{m.estimate===null?'Chưa rõ RPD':'Còn ≈ '+m.estimate+' / '+m.rpd}</b>
            <small>{m.attempts} lượt KTDOJ{m.external?' + '+m.external+' lượt khác':''}</small></div>
          <div className="row">
            <UiButton variant="link" size="default" className="link" disabled={busy||editing} aria-label={'Nhập RPD cho '+m.id}
              onClick={e=>{edit({model:m.id,revision,day:c.day,rpd:String(m.rpd??''),external:String(m.external)});warn('')
                e.currentTarget.closest('details')?.scrollIntoView({block:'start'})}}>RPD</UiButton>
            <UiButton variant="outline" size="default" className="btn" aria-label={'Chọn '+m.id} disabled={busy||!!meter||!selectable(m)||(!editing&&current===m.id)}
              onClick={()=>choose(m.id)}>{current===m.id?'Đang dùng':'Chọn'}</UiButton>
          </div>
        </div>)}
        {!rows.length&&<div className="empty">{c.checked?'Không tìm thấy model phù hợp.':'Nhấn Đồng bộ Gemini để lấy danh sách.'}</div>}
      </div>
      <small>Ngày {c.day} theo giờ Thái Bình Dương. Bộ đếm theo từng ID kể từ khi bật tính năng, gồm cả lỗi và lần thử lại.
        {' '}Nhấn RPD để nhập hạn mức. Ước tính có thể lệch khi nhiều tên model hoặc ứng dụng dùng chung quota. Lỗi 429 cũng có thể do giới hạn theo phút.</small>
    </div>
  </details>
}
