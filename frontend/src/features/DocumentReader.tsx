import { useEffect, useRef, useState } from 'react'
import { Archive, ChevronLeft, ChevronRight, Download, FileText, Minus, Plus, X } from 'lucide-react'
import type { PDFDocumentProxy, RenderTask } from 'pdfjs-dist'
import workerUrl from 'pdfjs-dist/build/pdf.worker.min.mjs?url'

type DocumentFile = {id:number; filename:string}

function DownloadFile({id,filename}:DocumentFile){
  return <a className="btn" download={filename} href={'/api/knowledge/'+id+'/file/'} title={'Tải '+filename}>
    <Download size={16}/>Tải về
  </a>
}

export function Attachment(file:DocumentFile){
  const [open,setOpen]=useState(false)
  const archive=/\.zip$/i.test(file.filename)
  return <div className="knowledge-attachment">
    <button type="button" className="knowledge-open" aria-haspopup="dialog" onClick={()=>setOpen(true)}>
      {archive?<Archive size={24}/>:<FileText size={24}/>}
      <span>{file.filename}<small>{archive?'Xem danh sách tệp':'Đọc tài liệu'}</small></span>
    </button>
    <DownloadFile {...file}/>
    {open&&<Reader file={file} close={()=>setOpen(false)}/>}
  </div>
}

function Reader({file,close}:{file:DocumentFile; close:()=>void}){
  const dialog=useRef<HTMLDialogElement>(null)
  const [pdf,setPdf]=useState<PDFDocumentProxy>()
  const [text,setText]=useState<string>()
  const [error,setError]=useState('')
  const ext=file.filename.split('.').pop()?.toLowerCase()
  useEffect(()=>{
    const node=dialog.current!
    node.showModal()
    const controller=new AbortController()
    let task:ReturnType<typeof import('pdfjs-dist').getDocument>|undefined
    async function load(){
      const res=await fetch('/api/knowledge/'+file.id+'/preview/',{signal:controller.signal})
      if(!res.ok)throw new Error()
      if(ext==='pdf'){
        const [lib,data]=await Promise.all([import('pdfjs-dist'),res.arrayBuffer()])
        if(controller.signal.aborted)return
        lib.GlobalWorkerOptions.workerSrc=workerUrl
        task=lib.getDocument({data,maxImageSize:24_000_000})
        const doc=await task.promise
        if(!controller.signal.aborted)setPdf(doc)
      }else{
        const content=await res.text()
        if(!controller.signal.aborted)setText(content)
      }
    }
    load().catch(()=>{
      if(!controller.signal.aborted)setError('Không thể đọc tài liệu này. Bạn có thể tải bản gốc.')
    })
    return ()=>{
      controller.abort()
      void task?.destroy()
      node.close()
    }
  },[ext,file.id])
  return <dialog ref={dialog} className="knowledge-reader" aria-label={file.filename}
    onCancel={e=>{e.preventDefault();close()}} onClick={e=>{if(e.target===dialog.current)close()}}>
    <div className="reader-head">
      <strong title={file.filename}>{file.filename}</strong>
      <DownloadFile {...file}/>
      <button className="reader-close" aria-label="Đóng tài liệu" onClick={close}><X size={18}/></button>
    </div>
    {error?<p className="reader-status" role="alert">{error}</p>:pdf?<PdfPages pdf={pdf}/>:text!==undefined?
      <div className="reader-body">
        {ext==='zip'?<p>Danh sách tệp trong gói ZIP</p>:['docx','pptx','xlsx'].includes(ext||'')&&
          <p>Bản xem trước dạng văn bản. Tải bản gốc để xem đầy đủ hình ảnh và định dạng.</p>}
        <pre className={ext==='xlsx'?'reader-sheet':''}>{text||'Tệp không có nội dung văn bản để hiển thị.'}</pre>
      </div>:<p className="reader-status" role="status">Đang mở tài liệu…</p>}
  </dialog>
}

function PdfPages({pdf}:{pdf:PDFDocumentProxy}){
  const [page,go]=useState(1)
  const [zoom,scale]=useState(100)
  const [width,resize]=useState(0)
  const [error,warn]=useState(false)
  const [loading,wait]=useState(true)
  const body=useRef<HTMLDivElement>(null)
  const canvas=useRef<HTMLCanvasElement>(null)
  useEffect(()=>{
    const observer=new ResizeObserver(entries=>resize(Math.floor(entries[0].contentRect.width)))
    observer.observe(body.current!)
    return ()=>observer.disconnect()
  },[])
  useEffect(()=>{
    if(!width)return
    let disposed=false,render:RenderTask|undefined
    warn(false);wait(true)
    const target=canvas.current!
    async function draw(){
      const sheet=await pdf.getPage(page)
      if(disposed)return
      const base=sheet.getViewport({scale:1})
      const cssWidth=Math.min(940,width)*zoom/100
      const cssHeight=cssWidth*base.height/base.width
      const ratio=Math.min(devicePixelRatio||1,2,8192/Math.max(cssHeight,cssWidth),
        Math.sqrt(12_000_000/(cssWidth*cssHeight)))
      if(!(ratio>0&&Number.isFinite(cssHeight)))throw new Error()
      const viewport=sheet.getViewport({scale:cssWidth/base.width*ratio})
      target.width=Math.ceil(viewport.width)
      target.height=Math.ceil(viewport.height)
      target.style.width=cssWidth+'px'
      target.style.height=cssHeight+'px'
      render=sheet.render({canvas:target,viewport})
      await render.promise
      sheet.cleanup()
    }
    draw().catch(()=>{if(!disposed)warn(true)}).finally(()=>{if(!disposed)wait(false)})
    return ()=>{disposed=true;render?.cancel()}
  },[pdf,page,width,zoom])
  useEffect(()=>{body.current?.scrollTo(0,0)},[page])
  function jump(value:number){
    if(Number.isInteger(value)&&value>=1&&value<=pdf.numPages)go(value)
  }
  return <>
    <div className="reader-tools">
      <button aria-label="Trang trước" disabled={page===1} onClick={()=>go(page-1)}><ChevronLeft size={18}/></button>
      <input key={page} aria-label="Số trang" type="number" min={1} max={pdf.numPages} defaultValue={page}
        onKeyDown={e=>{if(e.key==='Enter')e.currentTarget.blur()}}
        onBlur={e=>{jump(e.target.valueAsNumber);e.target.value=String(page)}}/>
      <span>/ {pdf.numPages}</span>
      <button aria-label="Trang sau" disabled={page===pdf.numPages} onClick={()=>go(page+1)}><ChevronRight size={18}/></button>
      <button aria-label="Thu nhỏ" disabled={zoom<=50} onClick={()=>scale(zoom-25)}><Minus size={16}/></button>
      <span>{zoom}%</span>
      <button aria-label="Phóng to" disabled={zoom>=250} onClick={()=>scale(zoom+25)}><Plus size={16}/></button>
    </div>
    <div className="reader-body" ref={body} aria-busy={loading}>
      {loading&&<p role="status" className="reader-status">Đang mở trang {page}…</p>}
      {error&&<p role="alert" className="reader-status">Không thể hiển thị trang {page}.</p>}
      <canvas ref={canvas} aria-label={'Trang '+page} style={{visibility:loading||error?'hidden':'visible'}}/>
    </div>
  </>
}
