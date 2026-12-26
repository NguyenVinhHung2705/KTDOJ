import {useEffect, useRef, useState} from 'react'

const starters = {
  CPP17: '#include <iostream>\nusing namespace std;\n\nint main() {\n    \n    return 0;\n}\n',
  PY3: '# Python 3\n',
}
export type Language = keyof typeof starters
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
function load(scope:string, lang:Language){
  const key = scope+':'+lang
  const cached = unsavedInTab.get(key)
  if(cached)return cached
  const base = read(key)
  return {base, text:base??starters[lang], filename:'', warning:''}
}

export function useDraft(scope:string, languages:Partial<Record<Language,string>>) {
  const options = (Object.keys(starters) as Language[]).filter(id=>languages[id])
  const [language,setLanguage] = useState<Language>(()=>{
    const saved = read(scope) as Language
    return options.includes(saved)?saved:options[0]??'CPP17'
  })
  const [drafts,setDrafts] = useState(()=>({CPP17:load(scope,'CPP17'),PY3:load(scope,'PY3')}))
  const current = drafts[language]
  const [error,message] = useState('')
  const [loading,setLoading] = useState(false)
  const alive = useRef(true)
  useEffect(()=>{
    alive.current = true
    const changed = (e:StorageEvent)=>{
      if(e.storageArea!==localStorage)return
      for(const lang of Object.keys(starters) as Language[]){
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

  function remember(lang:Language){
    setLanguage(lang)
    try {localStorage.setItem(scope,lang)} catch { /* The source remains in memory. */ }
  }
  const bases = useRef({CPP17:drafts.CPP17.base, PY3:drafts.PY3.base})
  function update(text:string,lang=language,filename=current.filename,overwrite=false){
    const key=scope+':'+lang
    let warning=''
    try {
      if(!overwrite && localStorage.getItem(key)!==bases.current[lang]){
        warning='Bản nháp đã thay đổi ở cửa sổ khác. Bản này chưa được lưu.'
      }else{
        localStorage.setItem(key,text)
        bases.current[lang]=text
        localStorage.setItem(scope,lang)
      }
    }catch{warning='Không lưu được mã trên trình duyệt. Hãy sao chép trước khi rời trang.'}
    const base=bases.current[lang]
    const next={base,text,filename,warning}
    if(warning)unsavedInTab.set(key,next)
    else unsavedInTab.delete(key)
    setDrafts(old=>({...old,[lang]:next}))
  }
  function change(lang:Language){
    if(loading || lang===language || !options.includes(lang))return
    if(current.text!==starters[language] && !window.confirm('Chuyển ngôn ngữ và giữ bản nháp hiện tại?'))return
    message('')
    remember(lang)
  }
  async function upload(file:File){
    if(loading)return
    const lang=file.name.endsWith('.py')?'PY3':'CPP17'
    if(file.size>65536 || bytes(file.name)>160 || !/[.](cpp|py)$/.test(file.name))
      return message('Chọn tệp .cpp hoặc .py tối đa 64 KiB, tên tối đa 160 byte.')
    if(!options.includes(lang))return message('Ngôn ngữ của tệp đang tạm ngừng.')
    setLoading(true)
    try{
      const text=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer()).replace(/\r\n?/g,'\n')
      if(!alive.current)return
      if(!text.trim() || text.includes('\0'))return message('Tệp rỗng hoặc có ký tự không hợp lệ.')
      if(drafts[lang].text!==starters[lang] && drafts[lang].text!==text &&
        !window.confirm('Thay bản nháp '+languages[lang]+' bằng nội dung tệp?'))return
      remember(lang); update(text,lang,file.name); message('')
    }catch{message('Không đọc được tệp. Hãy kiểm tra mã hóa UTF-8.')}
    finally{setLoading(false)}
  }
  function save(){
    if(read(scope+':'+language)!==current.base && !window.confirm('Ghi đè bản nháp đã lưu ở cửa sổ khác?'))return
    update(current.text,language,current.filename,true)
  }
  return {language,options,change,source:current.text,filename:current.filename,
    warning:current.warning,update,upload,loading,save,error}
}
