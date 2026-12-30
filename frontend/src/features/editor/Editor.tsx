import { Checkbox } from '@/components/ui/checkbox'
import {Modal} from '@/components/Modal'
import {Button as UiButton} from '@/components/ui/button'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import CodeMirror from '@uiw/react-codemirror'
import { EditorState, Prec, type Extension } from '@codemirror/state'
import { keymap, tooltips } from '@codemirror/view'
import { indentUnit, StreamLanguage } from '@codemirror/language'
import { cpp } from '@codemirror/lang-cpp'
import { python } from '@codemirror/lang-python'
import { oneDark } from '@codemirror/theme-one-dark'
import { indentWithTab, insertNewline } from '@codemirror/commands'
import { acceptCompletion, autocompletion, completionKeymap, nextSnippetField, prevSnippetField } from '@codemirror/autocomplete'
import { Check, RotateCcw, X } from 'lucide-react'
import { languageName, perLanguage, type Language } from '../languages'
import { completionSource, personalCompletions } from './completion'
import type { Snippet } from './Snippets'
import './Editor.css'

const defaults={spaces:4, suggest:true, descriptions:true, brackets:true, indent:true}
type Preferences=typeof defaults
const switches=[
  ['suggest','Tự động gợi ý code'],
  ['descriptions','Hiển thị mô tả gợi ý'],
  ['brackets','Tự động đóng ngoặc'],
  ['indent','Tự động thụt dòng'],
] as const
const widths=Array.from({length:8},(_,i)=>i+1)

function read(key:string):Preferences {
  const prefs={...defaults}
  try {
    const saved=JSON.parse(localStorage.getItem(key)||'{}')
    if(widths.includes(saved.spaces))prefs.spaces=saved.spaces
    for(const [option] of switches){
      if(typeof saved[option]==='boolean')prefs[option]=saved[option]
    }
  }catch { /* Invalid or unavailable storage. */ }
  return prefs
}

export function useEditorPreferences(owner:number) {
  const prefix='ktdoj:editor:v1:'+owner+':'
  const [all,setAll]=useState(()=>perLanguage(lang=>read(prefix+lang)))
  const [unsaved,setUnsaved]=useState(false)
  function change(lang:Language,value:Preferences) {
    setAll(previous=>({...previous,[lang]:value}))
    try {
      localStorage.setItem(prefix+lang,JSON.stringify(value))
      setUnsaved(false)
    }catch {setUnsaved(true)}
  }
  return {all,unsaved,change}
}

type DialogProps={
  close:()=>void
  language:Language
  prefs:ReturnType<typeof useEditorPreferences>
}

export function EditorSettings({close,language,prefs}:DialogProps) {
  const value=prefs.all[language]
  const update=(patch:Partial<Preferences>)=>prefs.change(language,{...value,...patch})
  return <Modal className="sd-editor-settings" title="Cài đặt trình soạn thảo" close={close}>
    <div className="row between">
      <h2>Trình soạn thảo</h2>
      <UiButton variant="ghost" size="icon" className="icon" aria-label="Đóng" onClick={()=>close()}><X size={17}/></UiButton>
    </div>
    <p>Áp dụng cho <b>{languageName(language)}</b> ở mọi bài tập trên trình duyệt này.</p>
    <div className="sd-options">
      <label>Số dấu cách mỗi lần thụt
        <UiNativeSelect inline value={value.spaces} onChange={event=>update({spaces:Number(event.target.value)})}>
          {widths.map(n=><option key={n} value={n}>{n}</option>)}
        </UiNativeSelect>
      </label>
      {switches.map(([key,label])=><label key={key}>{label}
        <Checkbox checked={value[key]} onCheckedChange={checked=>update({[key]:checked===true})}/>
      </label>)}
    </div>
    <div className="sd-shortcuts">
      <span><kbd>Ctrl</kbd> + <kbd>Space</kbd> Gợi ý</span>
      <span><kbd>Tab</kbd> / <kbd>Enter</kbd> Chọn</span>
      <span><kbd>Esc</kbd> Đóng</span>
      <span><kbd>Ctrl</kbd> + <kbd>/</kbd> Bình luận</span>
    </div>
    {prefs.unsaved&&<p role="status">Trình duyệt chỉ giữ thay đổi trong trang này.</p>}
    <div className="row between">
      <UiButton variant="link" size="default" className="link" onClick={()=>update(defaults)}><RotateCcw size={14}/>Đặt lại mặc định</UiButton>
      <UiButton variant="default" size="default" className="btn primary" onClick={()=>close()}><Check size={15}/>Xong</UiButton>
    </div>
  </Modal>
}

const modes:Partial<Record<Language,Extension>>={CPP17:cpp(),PY3:python()}
const loadMode={
  C11:async()=>StreamLanguage.define((await import('@codemirror/legacy-modes/mode/clike')).c),
  PAS:async()=>{
    const {pascal}=await import('@codemirror/legacy-modes/mode/pascal')
    // Count only keyword tokens, so strings and comments cannot change indentation.
    return StreamLanguage.define({
      name:'pascal',
      startState:(unit:number)=>({depth:0,unit,tokenize:null}),
      token(stream,state){
        const style=pascal.token(stream,state)
        if(style==='keyword'){
          const word=stream.current().toLowerCase()
          if(/^(begin|case|record|repeat|try)$/.test(word))state.depth++
          if(/^(end|until)$/.test(word))state.depth=Math.max(0,state.depth-1)
        }
        return style
      },
      indent:(state,after)=>state.unit*Math.max(0,state.depth-(/^(end|until)\b/i.test(after)?1:0)),
      languageData:{
        indentOnInput:/^\s*(end|until)\b/i,
        commentTokens:{line:'//',block:{open:'(*',close:'*)'}},
      },
    })
  },
  JAVA:async()=>(await import('@codemirror/lang-java')).java(),
  RUST:async()=>(await import('@codemirror/lang-rust')).rust(),
}
function useMode(language:Language){
  const [mode,setMode]=useState<Extension|undefined>(()=>modes[language])
  const [failed,setFailed]=useState(false)
  useEffect(()=>{
    if(language==='CPP17'||language==='PY3')return
    if(modes[language]){setMode(modes[language]);return}
    let live=true
    loadMode[language]().then(extension=>{
      modes[language]=extension
      if(live)setMode(extension)
    }).catch(()=>{if(live)setFailed(true)})
    return ()=>{live=false}
  },[language])
  return {mode,failed}
}
function configure(language:Language,prefs:Preferences,dark:boolean,snippets:Snippet[],mode:Extension) {
  const {spaces,suggest,descriptions,brackets,indent}=prefs
  const personal=personalCompletions(snippets,descriptions)
  const sources=[completionSource(language,descriptions)]
  if(snippets.length)sources.push(personal.source)
  const basicSetup={
    autocompletion:false, completionKeymap:false, indentOnInput:indent,
    closeBrackets:brackets, closeBracketsKeymap:brackets,
  }
  const extensions=[
    mode,
    EditorState.tabSize.of(spaces),indentUnit.of(' '.repeat(spaces)),
    // The solve panels clip overflow. Keep the popup anchored to the caret in the viewport.
    tooltips({parent:document.body}),
    autocompletion({
      override:sources,
      defaultKeymap:false,activateOnTyping:suggest,interactionDelay:0,
      tooltipClass:()=>dark?'sd-complete sd-complete-dark':'sd-complete',
    }),
    Prec.highest(keymap.of([
      ...completionKeymap,
      {key:'Enter',run:personal.acceptPending},
      {key:'Tab',run:acceptCompletion},
      {key:'Tab',run:nextSnippetField,shift:prevSnippetField},
      indentWithTab,
      ...indent?[]:[{key:'Enter',run:insertNewline,shift:insertNewline}],
    ])),
  ]
  return {basicSetup,extensions}
}

type Props={
  language:Language
  snippets:Snippet[]
  prefs:Preferences
  dark:boolean
  readOnly:boolean
  value:string
  update:(text:string)=>void
}

export function SolutionEditor({language,prefs,dark,readOnly,value,update,snippets}:Props) {
  // UIW reconfigures CodeMirror whenever onChange changes identity, cancelling active snippets.
  const latest=useRef(update)
  useLayoutEffect(()=>{latest.current=update},[update])
  const onChange=useCallback((text:string)=>latest.current(text),[])
  const {mode,failed}=useMode(language)
  const config=useMemo(()=>configure(language,prefs,dark,snippets,mode??[]),[language,prefs,dark,snippets,mode])
  if(!mode&&!failed)return <div role="status">Đang tải hỗ trợ {languageName(language)}…</div>
  return <>{failed&&<div className="sd-alert" role="alert">Chưa tải được bộ tô màu. Hãy tải lại trang để thử lại.</div>}
    <CodeMirror className="sd-mirror" readOnly={readOnly} value={value} onChange={onChange}
    height="100%" theme={dark?oneDark:'light'} {...config} indentWithTab={false} aria-label="Mã nguồn"/></>
}
