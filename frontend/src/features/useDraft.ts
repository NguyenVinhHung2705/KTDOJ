import {ask} from '@/components/Confirm'
import {useEffect, useRef, useState} from 'react'

import { acceptedFiles, codes, compilers, editorLanguage, languages as definitions, perLanguage, type Compiler, type Language } from './languages'
export type { Language } from './languages'
export const bytes = (text:string)=>new Blob([text]).size

function read(key:string){
  try {return localStorage.getItem(key)}
  catch {return null}
}

// "base" is the last version this window actually read or saved, not another window's newer draft.
// Keep an unsaved draft in this tab if session expiry unmounts the editor.
// Only the same user, problem, entry and language can restore it on re-login.
type Draft = {base:string|null; text:string; filename:string; warning:string}
const unsavedInTab = new Map<string,Draft>()
function load(scope:string, lang:Language, starter:string){
  const key = scope+':'+lang
  const cached = unsavedInTab.get(key)
  if(cached)return cached
  const base = read(key)
  return {base, text:base??starter, filename:'', warning:''}
}

export function useDraft(scope:string, languages:Partial<Record<Compiler,string>>, prefs:Record<Language,{spaces:number}>) {
  // Capture the original starter for dirty checks. A preference change never edits an open draft.
  const [starters]=useState(()=>perLanguage(lang=>definitions[lang].template.replaceAll('\t',' '.repeat(prefs[lang].spaces))))
  const options = compilers.filter(id=>languages[id])
  const [compiler,setCompiler] = useState<Compiler>(()=>{
    const saved = read(scope) as Compiler
    return options.includes(saved)?saved:options[0]??'CPP17'
  })
  const language=editorLanguage(compiler)
  const [drafts,setDrafts] = useState(()=>perLanguage(lang=>load(scope,lang,starters[lang])))
  const current = drafts[language]
  const [error,message] = useState('')
  const [loading,setLoading] = useState(false)
  const alive = useRef(true)
  useEffect(()=>{
    alive.current = true
    const changed = (e:StorageEvent)=>{
      if(e.storageArea!==localStorage)return
      for(const lang of codes){
        if(e.key!==null && e.key!==scope+':'+lang)continue
        setDrafts(old=>{
          const d=old[lang]
          if(read(scope+':'+lang)===d.base)return old
          return {...old,[lang]:{...d,warning:'Bản nháp đã thay đổi ở cửa sổ khác.'}}
        })
      }
    }
    window.addEventListener('storage',changed)
    return ()=>{alive.current=false;window.removeEventListener('storage',changed)}
  },[scope])
  const unsaved = Object.values(drafts).some(d=>d.warning)
  useEffect(()=>{
    if(!unsaved)return
    const warn = (e:BeforeUnloadEvent)=>{e.preventDefault(); e.returnValue=true}
    window.addEventListener('beforeunload',warn)
    return ()=>window.removeEventListener('beforeunload',warn)
  },[unsaved])

  function remember(code:Compiler){
    setCompiler(code)
    try {localStorage.setItem(scope,code)} catch { /* The source remains in memory. */ }
  }
  const bases = useRef(perLanguage(lang=>drafts[lang].base))
  function update(text:string,code=compiler,filename=current.filename,overwrite=false){
    const lang=editorLanguage(code)
    const key=scope+':'+lang
    let warning=''
    try {
      if(!overwrite && localStorage.getItem(key)!==bases.current[lang]){
        warning='Bản nháp đã thay đổi ở cửa sổ khác. Bản này chưa được lưu.'
      }else{
        localStorage.setItem(key,text)
        bases.current[lang]=text
        localStorage.setItem(scope,code)
      }
    }catch{warning='Không lưu được mã trên trình duyệt. Hãy sao chép trước khi rời trang.'}
    const base=bases.current[lang]
    const next={base,text,filename,warning}
    if(warning)unsavedInTab.set(key,next)
    else unsavedInTab.delete(key)
    setDrafts(old=>({...old,[lang]:next}))
  }
  async function change(code:Compiler){
    if(loading || code===compiler || !options.includes(code))return
    if(editorLanguage(code)!==language && current.text!==starters[language] && !await ask('Chuyển ngôn ngữ và giữ bản nháp hiện tại?'))return
    if(!alive.current)return
    message('')
    remember(code)
  }
  async function upload(file:File){
    if(loading)return
    const lang=codes.find(id=>file.name.toLowerCase().endsWith(definitions[id].extension))
    if(file.size>65536 || bytes(file.name)>160 || !lang)
      return message('Chọn tệp '+acceptedFiles.replaceAll(',',', ')+' tối đa 64 KiB, tên tối đa 160 byte.')
    const code=lang===language&&options.includes(compiler)?compiler:options.find(id=>editorLanguage(id)===lang)
    if(!code)return message('Ngôn ngữ của tệp đang tạm ngừng.')
    setLoading(true)
    try{
      const text=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer()).replace(/\r\n?/g,'\n')
      if(!alive.current)return
      if(!text.trim() || text.includes('\0'))return message('Tệp rỗng hoặc có ký tự không hợp lệ.')
      if(drafts[lang].text!==starters[lang] && drafts[lang].text!==text &&
        !await ask('Thay bản nháp '+languages[code]+' bằng nội dung tệp?'))return
      if(!alive.current)return
      remember(code); update(text,code,file.name); message('')
    }catch{message('Không đọc được tệp. Hãy kiểm tra mã hóa UTF-8.')}
    finally{setLoading(false)}
  }
  async function save(){
    const previous=read(scope+':'+language)
    if(previous!==current.base && !await ask('Ghi đè bản nháp đã lưu ở cửa sổ khác?'))return
    if(!alive.current||previous!==read(scope+':'+language))return
    update(current.text,compiler,current.filename,true)
  }
  return {language,compiler,options,change,source:current.text,filename:current.filename,
    warning:current.warning,update,upload,loading,save,error}
}
