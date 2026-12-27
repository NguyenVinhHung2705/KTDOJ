import { useEffect, useRef, useState, type FormEvent, type RefObject } from 'react'
import { Braces, Check, Plus, Trash2, X } from 'lucide-react'
import { bytes, type Language } from '../useDraft'
import { codes, languages, perLanguage } from '../languages'
import './Snippets.css'

export type Snippet={trigger:string; body:string}
const empty:Snippet={trigger:'',body:''}

function decode(raw:string|null):Snippet[] {
  if(!raw)return []
  const list=JSON.parse(raw)
  if(!Array.isArray(list)||list.some(item=>
    typeof item?.trigger!=='string'||!item.trigger.trim()||typeof item.body!=='string'||!item.body.trim()
  ))throw Error('Invalid snippets')
  return list
}

function read(key:string) {
  try {return decode(localStorage.getItem(key))}
  catch {return []}
}

export function useSnippets(owner:number) {
  const prefix='ktdoj:snippets:v1:'+owner+':'
  const [all,setAll]=useState(()=>perLanguage(lang=>read(prefix+lang)))
  useEffect(()=>{
    function sync(e:StorageEvent) {
      for(const lang of codes){
        if(e.key===null||e.key===prefix+lang){
          const values=read(prefix+lang)
          setAll(old=>({...old,[lang]:values}))
        }
      }
    }
    window.addEventListener('storage',sync)
    return ()=>window.removeEventListener('storage',sync)
  },[prefix])

  // Re-read before writing so another tab's unrelated edits are preserved.
  function save(lang:Language,original:Snippet|null,next:Snippet|null):string {
    try {
      const key=prefix+lang
      const values=decode(localStorage.getItem(key))
      const index=original?values.findIndex(s=>s.trigger===original.trigger):-1
      if(original&&values[index]?.body!==original.body)
        return 'Snippet đã thay đổi ở cửa sổ khác. Hãy sao chép nội dung rồi mở lại.'
      if(next){
        if(values.some((s,i)=>s.trigger===next.trigger&&i!==index))
          return 'Từ khóa đã có trong danh sách. Hãy chọn từ khác hoặc sửa snippet cũ.'
        if(index===-1)values.push(next)
        else values[index]=next
      }else if(index!==-1)values.splice(index,1)
      localStorage.setItem(key,JSON.stringify(values))
      setAll(old=>({...old,[lang]:values}))
      return ''
    }catch {
      return 'Không lưu được trên trình duyệt này. Hãy sao chép nội dung và kiểm tra bộ nhớ trình duyệt.'
    }
  }
  return {all,save}
}

type Props={
  dialog:RefObject<HTMLDialogElement|null>
  language:Language
  snippets:ReturnType<typeof useSnippets>
  spaces:number
  suggest:boolean
}

export function SnippetDialog({dialog,language,snippets,spaces,suggest}:Props) {
  const list=snippets.all[language]
  const [original,select]=useState<Snippet|null>(null)
  const [value,setValue]=useState(empty)
  const [error,message]=useState('')
  const field=useRef<HTMLInputElement>(null)
  const initial=original??empty
  const dirty=value.trigger!==initial.trigger||value.body!==initial.body
  const canLeave=()=>!dirty||window.confirm('Bỏ thay đổi chưa lưu của snippet này?')
  function edit(item:Snippet|null) {
    select(item)
    setValue(item??empty)
    message('')
  }
  function choose(item:Snippet|null) {
    if(!canLeave())return
    edit(item)
    field.current?.focus()
  }
  function submit(e:FormEvent) {
    e.preventDefault()
    const trigger=value.trigger.trim()
    if(!trigger)return message('Nhập từ khóa để gõ nhanh.')
    if(!value.body.trim())return message('Nhập nội dung cần chèn.')
    if(value.body.includes('\0')||bytes(value.body)>65536)
      return message('Nội dung phải nằm trong giới hạn mã nguồn 64 KiB và không chứa ký tự NUL.')
    const issue=snippets.save(language,original,{trigger,body:value.body})
    if(issue)return message(issue)
    dialog.current?.close()
  }
  function remove() {
    if(!original||!window.confirm('Xóa snippet “'+original.trigger+'”?'))return
    const issue=snippets.save(language,original,null)
    if(issue)return message(issue)
    edit(null)
    field.current?.focus()
  }

  return <dialog className="sd-snippets" ref={dialog} aria-label="Snippet của tôi"
    onCancel={e=>{if(!canLeave())e.preventDefault()}}
    onClose={e=>{
      edit(null)
      e.currentTarget.closest('.editor')?.querySelector<HTMLElement>('.cm-content')?.focus()
    }}>
    <div className="row between">
      <h2><Braces size={19}/> Snippet của tôi <small>{language==='CPP17'?'C++':languages[language].label}</small></h2>
      <button className="icon" aria-label="Đóng" onClick={()=>{if(canLeave())dialog.current?.close()}}><X size={18}/></button>
    </div>
    <p>Gõ từ khóa trong editor{suggest?'':', nhấn Ctrl + Space'} rồi nhấn <b>Enter</b> để chèn toàn bộ nội dung.</p>
    <div className="sn-layout">
      <nav aria-label="Danh sách snippet">
        <button aria-pressed={!original} onClick={()=>choose(null)}><Plus size={15}/>Tạo mới</button>
        {list.map(item=><button key={item.trigger} title={item.trigger} aria-pressed={original?.trigger===item.trigger}
          onClick={()=>choose(item)}><Braces size={14}/><code>{item.trigger}</code></button>)}
      </nav>
      <form onSubmit={submit}>
        <label>Từ khóa
          <input ref={field} autoComplete="off" spellCheck={false} placeholder="Ví dụ: docnhanh"
            value={value.trigger} onChange={e=>{message('');setValue({...value,trigger:e.target.value})}}/>
        </label>
        <label>Nội dung snippet
          <textarea spellCheck={false} autoCapitalize="off" autoCorrect="off" wrap="off" style={{tabSize:spaces}}
            placeholder={languages[language].example}
            value={value.body} onChange={e=>{message('');setValue({...value,body:e.target.value})}}/>
        </label>
        <small>Lưu riêng cho tài khoản này trên trình duyệt, dùng được ở mọi bài tập.</small>
        {error&&<div role="alert" className="sd-alert">{error}</div>}
        <div className="row">
          {original&&<button type="button" className="link" onClick={remove}><Trash2 size={14}/>Xóa</button>}
          <button className="btn primary" type="submit"><Check size={16}/>Lưu snippet</button>
        </div>
      </form>
    </div>
  </dialog>
}
