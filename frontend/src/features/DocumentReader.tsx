import { Dialog, DialogContent, DialogTitle } from '@/components/ui/dialog'
import {Button as UiButton} from '@/components/ui/button'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Archive, BookOpen, Download, Paperclip, X } from 'lucide-react'
import type { PDFDocumentProxy } from 'pdfjs-dist'
import workerUrl from 'pdfjs-dist/build/pdf.worker.min.mjs?url'
import PdfReader, { restoreReading } from './PdfReader'

export type DocumentFile = {id:number; filename:string; title:string; author:string; viewer?:number}

function DownloadFile({id,filename}:DocumentFile){
  return <UiButton asChild variant="outline"><a className="btn" download={filename} href={'/api/knowledge/'+id+'/file/'} title={'Tải '+filename} aria-label="Tải về">
    <Download size={16}/><span>Tải về</span>
  </a></UiButton>
}

export function Attachment({children,...file}:DocumentFile & {children:ReactNode}){
  const [open,setOpen]=useState(false)
  const format=file.filename.split('.').pop()?.toUpperCase()
  const archive=format==='ZIP'
  const reading=format==='PDF' ? restoreReading(file) : null
  const resume=reading && reading.seen.includes(reading.page) && reading.page>1
  const action=archive?'Xem danh sách tệp':resume?'Đọc tiếp trang '+reading.page:'Đọc tài liệu'
  const show=()=>setOpen(true)
  return <div className="knowledge-attachment">
    <div className="knowledge-details">
      <UiButton variant="ghost" size="fit" type="button" className="knowledge-cover" data-format={format} aria-label={'Mở '+file.title}
        aria-haspopup="dialog" onClick={show} tabIndex={-1}>
        <span>{format}</span>
        <svg viewBox="0 0 140 96" aria-hidden="true">
          <path d="M-4 80 32 54 62 78 104 37 146 55M32 54 78 18 104 37 98 96M62 78 78 18"/>
          <circle cx="32" cy="54" r="5"/><circle cx="62" cy="78" r="4"/>
          <circle cx="78" cy="18" r="5"/><circle cx="104" cy="37" r="6"/>
        </svg>
      </UiButton>
      {children}
    </div>
    <UiButton variant="ghost" size="fit" type="button" className="knowledge-file" title={file.filename} aria-haspopup="dialog" onClick={show}>
      <Paperclip size={15}/><span>{file.filename}</span>
    </UiButton>
    <div className="knowledge-actions">
      <UiButton variant="default" size="default" type="button" className="btn primary knowledge-open" aria-haspopup="dialog" onClick={show}>
        {archive?<Archive size={16}/>:<BookOpen size={17}/>}{action}
      </UiButton>
      <DownloadFile {...file}/>
    </div>
    {open&&<Reader file={file} close={()=>setOpen(false)}/>}
  </div>
}

function Reader({file,close}:{file:DocumentFile; close:()=>void}){
  const dialog=useRef<HTMLDivElement>(null)
  const [pdf,setPdf]=useState<PDFDocumentProxy>()
  const [text,setText]=useState<string>()
  const [error,setError]=useState('')
  const ext=file.filename.split('.').pop()?.toLowerCase()
  useEffect(()=>{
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
    }
  },[ext,file.id])
  return <Dialog open onOpenChange={open=>{if(!open)close()}}>
    <DialogContent ref={dialog} className={'knowledge-reader'+(pdf?' reader-wide':'')}
      aria-describedby={undefined} showCloseButton={false}
      onEscapeKeyDown={event=>{
        // First let the PDF reader dismiss its mobile outline or exit fullscreen.
        if(dialog.current?.querySelector('.pdf-reader[data-full=true],.pdf-reader[data-narrow=true] .pdf-sidebar'))event.preventDefault()
      }}>
      <DialogTitle className="tw:sr-only">{file.title}</DialogTitle>
      {pdf?<PdfReader key={file.viewer} file={file} pdf={pdf} close={close} download={<DownloadFile {...file}/>}/>:<>
        <div className="reader-head">
          <strong title={file.filename}>{file.filename}</strong>
          <DownloadFile {...file}/>
          <UiButton variant="ghost" size="icon-sm" className="reader-close" aria-label="Đóng tài liệu" onClick={close}><X size={18}/></UiButton>
        </div>
        {error?<p className="reader-status" role="alert">{error}</p>:text!==undefined?
          <div className="reader-body">
            {ext==='zip'?<p>Danh sách tệp trong gói ZIP</p>:['docx','pptx','xlsx'].includes(ext||'')&&
              <p>Bản xem trước dạng văn bản. Tải bản gốc để xem đầy đủ hình ảnh và định dạng.</p>}
            <pre className={ext==='xlsx'?'reader-sheet':''}>{text||'Tệp không có nội dung văn bản để hiển thị.'}</pre>
          </div>:<p className="reader-status" role="status">Đang mở tài liệu…</p>}
      </>}
    </DialogContent>
  </Dialog>
}
