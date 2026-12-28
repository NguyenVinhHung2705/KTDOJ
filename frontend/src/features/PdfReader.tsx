import {Button as UiButton} from '@/components/ui/button'
import {Input as UiInput} from '@/components/ui/input'
import { useCallback, useEffect, useLayoutEffect, useRef, useState, type KeyboardEvent, type ReactNode } from 'react'
import { ArrowLeft, Check, ChevronDown, ChevronLeft, ChevronRight, Columns2, FileText, GraduationCap, Scan,
  Maximize, Minimize, Minus, PanelLeftClose, PanelLeftOpen, Plus, X } from 'lucide-react'
import type { PDFDocumentProxy, RenderTask } from 'pdfjs-dist'
import type { DocumentFile } from './DocumentReader'
import './PdfReader.css'

type ReaderProps = {
  file:DocumentFile
  pdf:PDFDocumentProxy
  close:()=>void
  download:ReactNode
}
type Chapter = {id:number; title:string; page:number; children:Chapter[]}
type Bookmark = Awaited<ReturnType<PDFDocumentProxy['getOutline']>>[number]
type Reading = {page:number; seen:number[]}

function readingKey(file:DocumentFile) {
  return 'ktdoj:reading:'+(file.viewer??'guest')+':'+file.id
}

export function restoreReading(file:DocumentFile, count=Number.MAX_SAFE_INTEGER):Reading {
  try {
    const saved = JSON.parse(sessionStorage.getItem(readingKey(file)) || 'null')
    const valid = (n:number) => Number.isInteger(n) && n >= 1 && n <= count
    if (valid(saved?.page) && Array.isArray(saved.seen)) {
      return {page:saved.page, seen:Array.from(new Set<number>(saved.seen.filter(valid)))}
    }
  } catch { /* Storage can be disabled. */ }
  return {page:1, seen:[]}
}

// PDF destinations can be named, page references, or zero-based page indices.
// Only internal jumps are used. Never follow URLs embedded in an outline.
async function chaptersFor(pdf:PDFDocumentProxy, signal:AbortSignal) {
  let next = 0
  async function walk(items:Bookmark[], depth:number):Promise<Chapter[]> {
    const result:Chapter[] = []
    for (const item of items) {
      if (signal.aborted) break
      // Fall back to page previews for abnormally large or cyclic outlines.
      if (depth > 16 || next >= 1000) throw new Error('Outline too large')
      const id = next++
      let page = 0
      try {
        const dest = typeof item.dest === 'string' ? await pdf.getDestination(item.dest) : item.dest
        if (dest?.length) {
          const index = typeof dest[0] === 'number' ? dest[0] : await pdf.getPageIndex(dest[0])
          if (Number.isInteger(index) && index >= 0 && index < pdf.numPages) page = index + 1
        }
      } catch { /* A broken bookmark must not hide its siblings. */ }
      const children = item.items?.length ? await walk(item.items, depth+1) : []
      page ||= children[0]?.page
      if (page) result.push({id, title:item.title?.trim() || 'Trang '+page, page, children})
    }
    return result
  }
  return walk(await pdf.getOutline() || [], 0)
}

function currentChapter(items:Chapter[], page:number, selected?:number) {
  let match:Chapter|undefined
  function visit(entries:Chapter[]) {
    for (const item of entries) {
      if (item.page <= page && (!match || item.page > match.page || item.id === selected)) match = item
      visit(item.children)
    }
  }
  visit(items)
  return match
}

type ContentsProps = {
  items:Chapter[]
  current?:number
  seen:number[]
  jump:(page:number, chapter?:number)=>void
}
function Contents({items, current, seen, jump}:ContentsProps) {
  const [folded, fold] = useState<number[]>([])
  return <ul className="pdf-contents">
    {items.map(item=>{
      const expanded = !folded.includes(item.id)
      return <li key={item.id}>
        <div className="pdf-entry" data-active={item.id===current}>
          {item.children.length>0 && <UiButton variant="embedded" size="embedded" aria-label={(expanded?'Thu gọn ':'Mở rộng ')+item.title}
            aria-expanded={expanded} onClick={()=>fold(expanded?[...folded,item.id]:folded.filter(id=>id!==item.id))}>
            {expanded?<ChevronDown size={16}/>:<ChevronRight size={16}/>}
          </UiButton>}
          <UiButton variant="embedded" size="embedded" className="pdf-chapter" aria-current={item.id===current?'location':undefined}
            onClick={()=>jump(item.page,item.id)}>
            <span>{item.title}</span>
            <small>{seen.includes(item.page)&&<Check size={13}/>}tr. {item.page}</small>
          </UiButton>
        </div>
        {expanded && item.children.length>0 && <Contents items={item.children} current={current} seen={seen} jump={jump}/>}
      </li>
    })}
  </ul>
}

// A small window of previews keeps even very long scanned documents inexpensive.
function Thumbnail({pdf, page}:{pdf:PDFDocumentProxy; page:number}) {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(()=>{
    const canvas = ref.current!
    let task:RenderTask|undefined, disposed = false
    const observer = new IntersectionObserver(([entry])=>{
      if (!entry.isIntersecting || disposed) return
      observer.disconnect()
      void pdf.getPage(page).then(async sheet=>{
        if (disposed) return
        const base = sheet.getViewport({scale:1})
        const viewport = sheet.getViewport({scale:Math.min(240/base.width,280/base.height)})
        canvas.width = Math.ceil(viewport.width)
        canvas.height = Math.ceil(viewport.height)
        task = sheet.render({canvas,viewport})
        await task.promise
        sheet.cleanup()
      }).catch(()=>{ /* Page number stays available even when preview fails. */ })
    })
    observer.observe(canvas)
    return ()=>{ disposed=true; observer.disconnect(); task?.cancel() }
  },[pdf,page])
  return <canvas aria-hidden="true" ref={ref}/>
}

function Thumbnails({pdf,page,seen,jump}:{
  pdf:PDFDocumentProxy; page:number; seen:number[]; jump:(n:number)=>void
}) {
  const batch = 12
  const [first, setFirst] = useState(()=>page-(page-1)%batch)
  useEffect(()=>{ setFirst(page-(page-1)%batch) },[page])
  const last = Math.min(first+batch-1,pdf.numPages)
  return <>
    {pdf.numPages>batch && <div className="pdf-groups">
      <UiButton variant="embedded" size="embedded" aria-label="Nhóm trang trước" disabled={first===1} onClick={()=>setFirst(first-batch)}><ChevronLeft size={16}/></UiButton>
      <span>Trang {first}{first!==last && ' – '+last}</span>
      <UiButton variant="embedded" size="embedded" aria-label="Nhóm trang sau" disabled={last===pdf.numPages} onClick={()=>setFirst(first+batch)}><ChevronRight size={16}/></UiButton>
    </div>}
    <div className="pdf-previews">
      {Array.from({length:last-first+1},(_,i)=>first+i).map(n=>
        <UiButton variant="embedded" size="embedded" key={n} aria-current={page===n?'page':undefined} onClick={()=>jump(n)}>
          <span><Thumbnail pdf={pdf} page={n}/></span>
          <small>Trang {n}{seen.includes(n)&&<Check size={14}/>}</small>
        </UiButton>)}
    </div>
  </>
}

// Look for the widest break near the middle of a portrait page. A continuous
// table, photo or drawing stays on one sheet. The small sample is for analysis
// only: both visible halves are copied from the original high-resolution render.
function readingBreak(source:HTMLCanvasElement) {
  const sample = document.createElement('canvas')
  const h = sample.height = Math.min(1100,source.height)
  const w = sample.width = Math.round(source.width*h/source.height)
  const ctx = sample.getContext('2d',{willReadFrequently:true})
  if (!ctx || w<180) return 0
  ctx.drawImage(source,0,0,w,h)
  const pixels = ctx.getImageData(0,0,w,h).data
  let run=0, best=0, cut=0, above=0, below=0
  for (let y=0; y<h; y++) {
    let ink=0, body=false
    for (let x=0; x<w; x++) {
      const k = (y*w+x)*4
      if (pixels[k]>=246 && pixels[k+1]>=246 && pixels[k+2]>=246) continue
      ink++
      // Printed documents can carry a narrow vertical stamp in the outer margin.
      if (x>w*.05 && x<w*.95) body=true
    }
    if (ink>w*.05) {
      if (y<h*.44) above++
      if (y>h*.56) below++
    }
    if (y<h*.44 || y>h*.56 || body || ink>w*.02) { run=0; continue }
    run++
    const mid = y-(run-1)/2
    const score = run-Math.abs(mid-h/2)*.16
    if (run>=h*.006 && score>best) { best=score; cut=mid }
  }
  return above>h*.04 && below>h*.04 ? Math.round(source.height*cut/h) : 0
}

function drawColumns(source:HTMLCanvasElement, target:HTMLCanvasElement, cut:number) {
  const {width,height} = source
  const gap = Math.ceil(width*.022)
  const padding = Math.ceil(width*.04)
  target.width = 2*width+gap
  target.height = Math.max(cut,height-cut)+padding
  const ctx = target.getContext('2d')!
  ctx.fillStyle = 'white'
  ctx.fillRect(0,0,width,target.height)
  ctx.fillRect(width+gap,0,width,target.height)
  ctx.drawImage(source,0,0,width,cut,0,0,width,cut)
  ctx.drawImage(source,0,cut,width,height-cut,width+gap,padding,width,height-cut)
}

function PageView({pdf, page, zoom, large, onRead}:{
  pdf:PDFDocumentProxy; page:number; zoom:number; large:boolean; onRead:(n:number,canSplit:boolean)=>void
}) {
  const [size, resize] = useState({width:0,height:0})
  const [status, setStatus] = useState<'loading'|'ready'|'error'>('loading')
  const stage = useRef<HTMLDivElement>(null)
  const scroll = useRef<HTMLDivElement>(null)
  const canvas = useRef<HTMLCanvasElement>(null)
  useLayoutEffect(()=>{
    const observer = new ResizeObserver(([entry])=>{
      const {width,height} = entry.contentRect
      resize({width:Math.floor(width),height:Math.floor(height)})
    })
    observer.observe(stage.current!)
    return ()=>observer.disconnect()
  },[])
  useLayoutEffect(()=>{
    const {width,height} = size
    if (!width || !height) return
    const target = canvas.current!
    let disposed=false, render:RenderTask|undefined
    setStatus('loading')
    async function draw() {
      const sheet = await pdf.getPage(page)
      if (disposed) return
      const base = sheet.getViewport({scale:1})
      const fit = Math.min(width/base.width, height/base.height)
      const expanded = Math.min(width/(base.width*2.022),height/(base.height*.5+base.width*.04))
      const candidate = base.height>base.width && expanded>fit*1.24
      const scale = (candidate?expanded:fit)*zoom/100
      const w = base.width*scale, h = base.height*scale
      const ratio = Math.min(Math.max(devicePixelRatio||1,1.5),2,8192/Math.max(candidate?w*2.03:w,h),
        Math.sqrt(12_000_000/(w*h*(candidate?1.23:1))))
      if (!(ratio>0 && Number.isFinite(w) && Number.isFinite(h) && w>0 && h>0)) throw new Error('Invalid page')
      const viewport = sheet.getViewport({scale:scale*ratio})
      const source = candidate ? document.createElement('canvas') : target
      source.width = Math.ceil(viewport.width)
      source.height = Math.ceil(viewport.height)
      render = sheet.render({canvas:source,viewport})
      await render.promise
      sheet.cleanup()
      if (disposed) return
      const cut = candidate ? readingBreak(source) : 0
      if (cut && large) drawColumns(source,target,cut)
      else if (candidate) {
        target.width=source.width
        target.height=source.height
        target.getContext('2d')!.drawImage(source,0,0)
      }
      const cssScale = Math.min(width/target.width,height/target.height)*zoom/100
      target.style.width = Math.floor(target.width*cssScale)+'px'
      target.style.height = Math.floor(target.height*cssScale)+'px'
      target.dataset.columns = cut && large ? '2' : '1'
      const box = scroll.current!
      box.scrollTo(Math.max(0,(box.scrollWidth-box.clientWidth)/2),0)
      setStatus('ready')
      onRead(page,!!cut)
    }
    void draw().catch(()=>{ if (!disposed) setStatus('error') })
    return ()=>{disposed=true;render?.cancel()}
  },[pdf,page,size,zoom,large,onRead])
  return <div ref={stage} className="pdf-stage">
    <div className="pdf-scroll" ref={scroll} aria-busy={status==='loading'}>
      <canvas ref={canvas} aria-label={'Trang '+page} style={{visibility:status==='ready'?'visible':'hidden'}}/>
    </div>
    {status==='loading' && <span role="status">Đang mở trang {page}…</span>}
    {status==='error' && <span role="alert">Không thể hiển thị trang {page}. Bạn có thể tải bản gốc.</span>}
  </div>
}

const narrowScreen = '(max-width: 880px), (max-height: 480px)'

export default function PdfReader({file,pdf,close,download}:ReaderProps) {
  const root = useRef<HTMLDivElement>(null)
  const menu = useRef<HTMLElement>(null)
  const opener = useRef<HTMLButtonElement>(null)
  const storageKey = readingKey(file)
  const [reading, save] = useState(()=>restoreReading(file,pdf.numPages))
  const [page, go] = useState(reading.page)
  const [zoom, setZoom] = useState(100)
  const [canSplit, setCanSplit] = useState(false)
  const [large, setLarge] = useState(()=>{
    try { return sessionStorage.getItem('ktdoj:pdf-layout')!=='page' } catch { return true }
  })
  const [outline, setOutline] = useState<Chapter[]>()
  const [selected, select] = useState<number>()
  const active = currentChapter(outline||[],page,selected)
  const [narrow, setNarrow] = useState(()=>matchMedia(narrowScreen).matches)
  const [sidebar, showSidebar] = useState(!narrow)
  const [fullscreen, setFullscreen] = useState(false)
  const progress = (reading.seen.length/pdf.numPages).toLocaleString('vi-VN',{
    style:'percent', maximumFractionDigits:1
  })

  useEffect(()=>{
    const controller = new AbortController()
    void chaptersFor(pdf,controller.signal).catch(()=>[]).then(items=>{
      if (!controller.signal.aborted) setOutline(items)
    })
    return ()=>controller.abort()
  },[pdf])

  useEffect(()=>{
    const media = matchMedia(narrowScreen)
    function change(){
      setNarrow(media.matches)
      showSidebar(!media.matches)
    }
    function sync(){ setFullscreen(document.fullscreenElement===root.current) }
    media.addEventListener('change',change)
    document.addEventListener('fullscreenchange',sync)
    return ()=>{
      media.removeEventListener('change',change)
      document.removeEventListener('fullscreenchange',sync)
    }
  },[])

  useEffect(()=>{
    if (sidebar && narrow) menu.current?.querySelector('button')?.focus({preventScroll:true})
    else opener.current?.focus({preventScroll:true})
  },[sidebar,narrow])

  useEffect(()=>{
    const list = menu.current?.querySelector('.pdf-nav')
    const item = list?.querySelector('[aria-current]')
    if (!list || !item) return
    const box = list.getBoundingClientRect(), pos = item.getBoundingClientRect()
    if (pos.top < box.top || pos.bottom > box.bottom) list.scrollTop += pos.top-box.top-12
  },[sidebar,outline,page,active])

  const markRead = useCallback((n:number,available:boolean)=>{
    setCanSplit(available)
    save(old=>old.page===n && old.seen.includes(n)?old:{page:n,seen:old.seen.includes(n)?old.seen:[...old.seen,n]})
  },[])
  useEffect(()=>{
    try { sessionStorage.setItem(storageKey,JSON.stringify(reading)) } catch { /* Optional per-tab progress. */ }
  },[storageKey,reading])

  function jump(n:number, chapter?:number) {
    if (!Number.isInteger(n) || n<1 || n>pdf.numPages) return
    select(chapter)
    go(n)
    if (narrow) showSidebar(false)
  }
  function toggleLarge() {
    setLarge(!large)
    setZoom(100)
    try { sessionStorage.setItem('ktdoj:pdf-layout',large?'page':'large') } catch { /* Only this document. */ }
  }
  async function toggleFullscreen() {
    if (fullscreen) {
      if (document.fullscreenElement) await document.exitFullscreen().catch(()=>{})
      else setFullscreen(false)
    } else {
      try { await root.current!.requestFullscreen() }
      catch { setFullscreen(true) } // Borderless in-page mode on browsers without the fullscreen API.
    }
  }
  function keys(e:KeyboardEvent) {
    if (e.key==='Escape' && (narrow && sidebar || fullscreen)) {
      e.preventDefault()
      if (narrow && sidebar) showSidebar(false)
      else void toggleFullscreen()
      return
    }
    if (e.target instanceof HTMLInputElement || e.metaKey || e.ctrlKey || e.altKey || (narrow && sidebar)) return
    if (e.key==='ArrowLeft' || e.key==='ArrowRight') {
      e.preventDefault()
      jump(page+(e.key==='ArrowLeft'?-1:1))
    }
  }

  return <div ref={root} className="pdf-reader" data-full={fullscreen} data-narrow={narrow} onKeyDown={keys}>
    {sidebar && <>
      {narrow && <div className="pdf-shade" onClick={()=>showSidebar(false)}/>}
      <aside ref={menu} className="pdf-sidebar" aria-label="Thông tin tài liệu">
        <div className="pdf-info">
          <div className="pdf-top">
            <UiButton variant="embedded" size="embedded" onClick={close}><ArrowLeft size={16}/>Chia sẻ kiến thức</UiButton>
            {narrow?<UiButton variant="embedded" size="embedded" aria-label="Đóng mục lục" onClick={()=>showSidebar(false)}><X size={18}/></UiButton>
              :<span><FileText size={13}/>PDF</span>}
          </div>
          <h2 title={file.title}>{file.title}</h2>
          <div className="pdf-author"><GraduationCap size={17}/>{file.author}</div>
          <div className="pdf-progress">
            <span>Đã xem {reading.seen.length}/{pdf.numPages} trang</span><strong>{progress}</strong>
            <progress aria-label="Tiến độ đọc" max={pdf.numPages} value={reading.seen.length}/>
          </div>
        </div>
        <h3>{outline?.length?'Mục lục':'Các trang'}</h3>
        <nav className="pdf-nav" aria-label="Điều hướng tài liệu">
          {outline===undefined ? <small>Đang tải mục lục…</small> : outline.length
            ? <Contents items={outline} current={active?.id} seen={reading.seen} jump={jump}/>
            : <Thumbnails pdf={pdf} page={page} seen={reading.seen} jump={jump}/>}
        </nav>
      </aside>
    </>}
    <div className="pdf-workspace" inert={sidebar&&narrow}>
      <div className="pdf-toolbar">
        <UiButton variant="embedded" size="embedded" ref={opener} className="pdf-action" aria-label={sidebar?'Ẩn mục lục':'Hiện mục lục'}
          title={sidebar?'Ẩn mục lục':'Hiện mục lục'} aria-expanded={sidebar} onClick={()=>showSidebar(!sidebar)}>
          {sidebar?<PanelLeftClose size={18}/>:<PanelLeftOpen size={18}/>}
        </UiButton>
        <strong title={file.filename}>{active?.title || file.title}</strong>
        <div className="pdf-pages" role="group" aria-label="Chuyển trang">
          <UiButton variant="embedded" size="embedded" aria-label="Trang trước" title="Trang trước (←)" disabled={page===1}
            onClick={()=>jump(page-1)}><ChevronLeft size={18}/></UiButton>
          <UiInput key={page} aria-label="Số trang" type="number" inputMode="numeric" min={1} max={pdf.numPages} defaultValue={page}
            onFocus={e=>e.currentTarget.select()} onKeyDown={e=>{if(e.key==='Enter')e.currentTarget.blur()}}
            onBlur={e=>{jump(e.target.valueAsNumber);e.target.value=String(page)}}/>
          <span aria-live="polite" aria-label={'Trang '+page+' trên '+pdf.numPages}>/ {pdf.numPages}</span>
          <UiButton variant="embedded" size="embedded" aria-label="Trang sau" title="Trang sau (→)" disabled={page===pdf.numPages}
            onClick={()=>jump(page+1)}><ChevronRight size={18}/></UiButton>
        </div>
        <UiButton variant="embedded" size="embedded" className="pdf-large" aria-label="Đọc lớn" aria-pressed={canSplit && large} disabled={!canSplit}
          title={!canSplit?'Cần màn hình đủ rộng và trang dọc có khoảng trống ở giữa.':
            large?'Đang đọc từ trái sang phải. Nhấn để xem nguyên trang.':'Đọc lớn từ trái sang phải'}
          onClick={toggleLarge}><Columns2 size={16}/><span>Đọc lớn</span></UiButton>
        <div className="pdf-zoom">
          <UiButton variant="embedded" size="embedded" aria-label="Thu nhỏ" disabled={zoom<=50} onClick={()=>setZoom(zoom-25)}><Minus size={16}/></UiButton>
          <UiButton variant="embedded" size="embedded" onClick={()=>setZoom(100)} aria-label="Vừa khung" title="Vừa khung">
            {zoom===100?'Vừa khung':<><Scan size={14}/><span>{zoom}%</span></>}
          </UiButton>
          <UiButton variant="embedded" size="embedded" aria-label="Phóng to" disabled={zoom>=350} onClick={()=>setZoom(zoom+25)}><Plus size={16}/></UiButton>
        </div>
        <UiButton variant="outline" size="default" className="btn" onClick={()=>void toggleFullscreen()} aria-label={fullscreen?'Thoát toàn màn hình':'Toàn màn hình'}
          title={fullscreen?'Thoát toàn màn hình':'Toàn màn hình'}>
          {fullscreen?<Minimize size={16}/>:<Maximize size={16}/>}<span>{fullscreen?'Thu gọn':'Toàn màn hình'}</span>
        </UiButton>
        {download}
        <UiButton variant="embedded" size="embedded" className="pdf-action" aria-label="Đóng tài liệu" title="Đóng tài liệu" onClick={close}><X size={19}/></UiButton>
      </div>
      <div className="pdf-view">
        <PageView pdf={pdf} page={page} zoom={zoom} large={large} onRead={markRead}/>
      </div>
    </div>
  </div>
}
