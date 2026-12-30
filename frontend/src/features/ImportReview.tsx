import { Badge as UiBadge } from '@/components/ui/badge'
import {Input as UiInput} from '@/components/ui/input'
import {Button as UiButton} from '@/components/ui/button'
import {Textarea as UiTextarea} from '@/components/ui/textarea'
import { useState } from 'react'
import { api } from '../api/client'
import { Bot, Copy, Plus, Trash2 } from 'lucide-react'

export type Group={name:string;points:number;tests:string}

export function Subtasks({groups,onChange,points,hidden}:{groups:Group[];onChange:(groups:Group[])=>void;points:number;hidden:number[]}){
  const total=groups.reduce((n,g)=>n+g.points,0)
  function update(i:number,patch:Partial<Group>){
    onChange(groups.map((g,j)=>i===j?{...g,...patch}:g))
  }
  return <div className="bubble stack">
    <div className="imp-top"><b>Điểm theo subtask</b>
      <UiBadge variant="ghost" className={'badge '+(total===points?'level0':'level2')}>Đã chia {total} / {points} điểm</UiBadge></div>
    <small>Đúng tất cả test trong nhóm mới nhận điểm. Mỗi test ẩn thuộc đúng một nhóm. Nhập số test như 2-5, 8.</small>
    <small>Test ẩn theo thứ tự sau khi lưu · {hidden.join(', ')||'Chưa có test ẩn'}</small>
    {groups.map((g,i)=><div className="imp-group" key={i}>
      <label className="field">Tên nhóm<UiInput maxLength={32} value={g.name} onChange={e=>update(i,{name:e.target.value})}/></label>
      <label className="field">Điểm<UiInput type="number" min="1" max="1000" value={g.points||''} onChange={e=>update(i,{points:+e.target.value})}/></label>
      <label className="field">Số test<UiInput placeholder="2-5, 8" value={g.tests} onChange={e=>update(i,{tests:e.target.value})}/></label>
      <UiButton variant="ghost" size="icon" className="icon" aria-label={'Xóa nhóm '+g.name} onClick={()=>onChange(groups.filter((_,j)=>j!==i))}><Trash2 size={17}/></UiButton>
    </div>)}
    <div><UiButton variant="outline" size="default" className="btn" disabled={groups.length>=100} onClick={()=>onChange([...groups,
      {name:String(groups.length+1),points:Math.min(1000,Math.max(0,points-total)),tests:''}])}><Plus size={16}/>Thêm subtask</UiButton></div>
  </div>
}

type AIProps={id:number;updated:string;ready:boolean;resume?:boolean;notice?:string;lastCall:boolean;disabled:boolean;dirty:boolean;send:(action:string,data?:any)=>void}
export function AskAI({id,updated,ready,resume,notice,lastCall,disabled,dirty,send}:AIProps){
  const [prompt,setPrompt]=useState(''),[reply,setReply]=useState(''),[status,note]=useState('')
  async function copy(){
    try {
      const res=await api('manage/imports/'+id,{action:'prompt',updated})
      setPrompt(res.prompt)
      try{await navigator.clipboard.writeText(res.prompt);note('Đã sao chép. Dán yêu cầu vào dịch vụ AI của bạn.')}
      catch{note('Chọn và sao chép nội dung bên dưới.')}
    }catch(e){note((e as Error).message)}
  }
  function apply(){
    try{
      const proposal=JSON.parse(reply.trim().replace(/^\x60{3}(?:json)?/i,'').replace(/\x60{3}$/,''))
      note('');send('ai_json',{proposal})
    }catch{note('Kiểm tra lại JSON trả về từ AI.')}
  }
  return <section className="card stack">
    <div className="imp-top"><h2 className="row"><Bot size={20}/>Dịch đề, sinh lời giải và test</h2>
      {ready&&<UiButton variant="default" size="default" className="btn primary" disabled={disabled||dirty} onClick={()=>send('ai')}>{resume?'Sinh tiếp test':'Gửi đề cho AI'}</UiButton>}</div>
    {resume&&<div className="notice">Đã lưu tạm lời giải và mã chuẩn. Chọn Sinh tiếp test để dùng lại kết quả này. Lưu bản sửa thủ công sẽ xóa kết quả tạm.</div>}
    <small>AI nhận nội dung đề gốc, định dạng vào/ra và tên chủ đề. Giữ mã chuẩn và test ẩn có sẵn. Đề xuất mới thay phần hướng dẫn giải và cần chấm lại.</small>
    {dirty&&<div className="notice">Lưu thay đổi trước khi dùng AI.</div>}
    {lastCall&&!resume&&<div className="notice">Còn 1 lượt AI hôm nay. Nếu bài thiếu test ẩn, KTDOJ sẽ yêu cầu cả lời giải và test trong cùng một lượt.</div>}
    {!ready&&<small>{notice||'Chưa cấu hình dịch vụ AI.'} Bạn có thể dùng yêu cầu bên dưới với AI bên ngoài.</small>}
    <details><summary>Trao đổi với AI qua JSON</summary>
      <div className="stack">
        <div><UiButton variant="outline" size="default" className="btn" onClick={copy} disabled={disabled||dirty}><Copy size={16}/>Sao chép yêu cầu</UiButton></div>
        {status&&<div role="status" className="notice">{status}</div>}
        {prompt&&<UiTextarea aria-label="Yêu cầu AI" value={prompt} readOnly rows={5} onFocus={e=>e.target.select()}/>}
        <label className="field">Kết quả JSON từ AI<UiTextarea className="imp-code" value={reply} rows={6} onChange={e=>setReply(e.target.value)}/></label>
        <div><UiButton variant="default" size="default" className="btn primary" disabled={disabled||dirty||!reply.trim()} onClick={apply}>Áp dụng vào bản duyệt</UiButton></div>
      </div>
    </details>
  </section>
}
