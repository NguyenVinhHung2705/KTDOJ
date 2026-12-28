import {Button as UiButton} from '@/components/ui/button'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import {Input as UiInput} from '@/components/ui/input'
import { useState, type FormEvent } from 'react'
import { Bot, Settings2 } from 'lucide-react'
import { api } from '../api/client'
import ModelCatalog, { selectable, type CatalogData } from './ModelCatalog'

export type AISettings = {
  model:string; default:string; recent:string[]; allowed:string[]|null
  daily_limit:number|null; used:number; revision:number; notice:string
  catalog?:CatalogData; remaining?:number|null
}

type Draft = {choice:string; custom:string; limit:string; revision:number}

export default function ImportAISettings({settings:s,reload}:{settings:AISettings;reload:()=>void}){
  const [draft,edit]=useState<Draft|null>(null)
  const [busy,lock]=useState(false),[error,warn]=useState(''),[saved,note]=useState('')
  const rows=s.catalog?.rows??[]
  const options=s.allowed??[...new Set([...s.recent,...rows.filter(m=>m.listed).map(m=>m.id)])]
  const blocked=new Set(rows.filter(m=>!selectable(m)).map(m=>m.id))
  const limit=s.daily_limit
  const current=s.model||s.default
  function open(choice=s.model){
    edit({choice,custom:'',limit:draft?.limit??String(limit??''),revision:draft?.revision??s.revision})
    warn('');note('')
  }
  async function save(e:FormEvent){
    e.preventDefault()
    if(!draft||busy)return
    const model=draft.choice==='@new'?draft.custom.trim():draft.choice
    if(draft.choice==='@new'&&!model){warn('Hãy nhập ID model.');return}
    lock(true);warn('')
    try{
      const next:AISettings=await api('manage/imports/ai-settings',{
        model,daily_limit:draft.limit===''?null:Number(draft.limit),revision:draft.revision
      })
      note('Đã lưu. '+(next.notice||'Tác vụ mới sẽ dùng '+(next.model||next.default)+'.'))
      edit(null);reload()
    }catch(e){warn((e as Error).message);reload()}finally{lock(false)}
  }
  return <section className="card imp-ai" aria-label="Cấu hình AI">
    <div className="imp-top">
      <div className="row"><Bot size={20}/><b>Model AI</b><code>{current||'Chưa chọn'}</code>
        {!s.model&&current&&<small>Mặc định từ .env</small>}</div>
      <div className="row">
        <span>KTDOJ · {limit===0?'Đang tạm dừng':s.used+(limit===null?'':' / '+limit)+' lượt hôm nay'}
          {limit!==0&&s.remaining!=null?' · còn '+s.remaining:''}</span>
        {!draft&&<UiButton variant="outline" size="default" className="btn" onClick={()=>open()}><Settings2 size={16}/>Đổi model</UiButton>}
      </div>
    </div>
    {saved&&<div className="notice" role="status">{saved}</div>}
    {draft&&<form className="stack" onSubmit={save}>
      <div className="imp-grid">
        <label className="field">Model cho tác vụ mới
          <UiNativeSelect inline disabled={busy} value={draft.choice} onChange={e=>edit({...draft,choice:e.target.value})}>
            <option value="">Mặc định từ .env{s.default?' · '+s.default:''}</option>
            {options.map(name=><option disabled={blocked.has(name)} key={name}>{name}</option>)}
            {draft.choice&&draft.choice!=='@new'&&!options.includes(draft.choice)&&
              <option disabled value={draft.choice}>{draft.choice} · đã bị hạn chế</option>}
            {s.allowed===null&&<option value="@new">Nhập ID model khác…</option>}
          </UiNativeSelect>
          {draft.choice==='@new'&&<UiInput aria-label="ID model" placeholder="ID do nhà cung cấp công bố" autoComplete="off"
            value={draft.custom} onChange={e=>edit({...draft,custom:e.target.value})} disabled={busy}
            required maxLength={120} spellCheck={false}/>}
          <small>Chỉ nhập ID model, không dán khóa API hay URL.</small>
        </label>
        <label className="field">Giới hạn lượt gọi mỗi ngày
          <UiInput type="number" min={0} max={1000000} step={1} placeholder="Không giới hạn" disabled={busy}
            value={draft.limit} onChange={e=>edit({...draft,limit:e.target.value})}/>
          <small>Để trống nếu không giới hạn. Nhập 0 để tạm dừng. Tính cả lượt thử lại, đặt lại lúc 00:00 giờ Việt Nam.</small>
          {Number(draft.limit)===1&&<small>Với 1 lượt mỗi ngày, hãy dùng Gửi đề cho AI trong trang duyệt. Tự đăng cần 2–4 lượt mỗi bài.</small>}
        </label>
      </div>
      <div className="bubble stack">
        <span>Model mới áp dụng cho các đợt nhập sau khi lưu. Tác vụ đã xếp hàng giữ model cũ. Hạn mức áp dụng ngay cho mọi lượt gọi tiếp theo.</span>
        <small>KTDOJ không xác minh gói miễn phí hoặc giá khi lưu. Giới hạn lượt gọi không đảm bảo giới hạn số tiền.
          {' '}<a href="https://ai.google.dev/gemini-api/docs/pricing" target="_blank" rel="noreferrer">Xem giá Gemini</a></small>
      </div>
      {error&&<div role="alert" className="error">{error}</div>}
      <div className="row"><UiButton variant="default" size="default" className="btn primary" disabled={busy}>{busy?'Đang lưu…':'Lưu cấu hình AI'}</UiButton>
        <UiButton variant="outline" size="default" type="button" className="btn" disabled={busy} onClick={()=>edit(null)}>Hủy</UiButton></div>
    </form>}
    {s.catalog&&<ModelCatalog catalog={s.catalog} revision={s.revision} current={current} reload={reload}
      editing={!!draft} choose={id=>{
        if(busy)return
        open(id)
        requestAnimationFrame(()=>document.querySelector<HTMLSelectElement>('.imp-ai select')?.focus())
      }}/>}
  </section>
}
