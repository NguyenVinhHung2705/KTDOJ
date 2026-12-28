import { useEffect, useState } from 'react'
import { Monitor, Moon, Search, Sun, BookOpen, Trophy, UserRound, ArrowUpRight } from 'lucide-react'
import { useTheme } from 'next-themes'
import { api, go } from '@/api/client'
import { Button } from './ui/button'
import { Dialog, DialogContent, DialogTitle, DialogDescription } from './ui/dialog'
import { Command, CommandGroup, CommandInput, CommandItem, CommandList } from './ui/command'
import { DropdownMenu, DropdownMenuTrigger, DropdownMenuContent, DropdownMenuRadioGroup, DropdownMenuRadioItem } from './ui/dropdown-menu'

type Results = {problems:{title:string; code:string}[]; contests:{id:number; title:string}[]; users:string[]}
type Link = readonly [string,string]
const fold=(value:string)=>value.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replaceAll('đ','d')

function SearchBox({pages,close}:{pages:Link[];close:()=>void}) {
  const [opener]=useState(()=>document.activeElement)
  const [query,setQuery]=useState('')
  const [found,setFound]=useState<Results>()
  const [error,setError]=useState(false)
  const term=query.trim()
  useEffect(()=>{
    if(!term)return
    const controller=new AbortController()
    const timer=setTimeout(async()=>{
      try {
        const data=await api<Results>('search?q='+encodeURIComponent(term),undefined,controller.signal)
        if(!controller.signal.aborted)setFound(data)
      } catch { if(!controller.signal.aborted)setError(true) }
    },250)
    return ()=>{clearTimeout(timer);controller.abort()}
  },[term])
  const groups:[string,typeof Search,Link[]][]=[
    ['Đi đến',ArrowUpRight,pages.filter(([url,title])=>fold(title+' '+url).includes(fold(term)))],
    ['Bài tập',BookOpen,found?.problems.map(p=>['problem/'+encodeURIComponent(p.code),p.code+' · '+p.title] as const)??[]],
    ['Cuộc thi',Trophy,found?.contests.map(c=>['contests/'+c.id,c.title] as const)??[]],
    ['Người dùng',UserRound,found?.users.map(u=>['profile/'+encodeURIComponent(u),u] as const)??[]],
  ]
  return <DialogContent className="quick-search tw:p-0 tw:overflow-hidden" showCloseButton={false} onCloseAutoFocus={event=>{
    if(opener instanceof HTMLElement&&opener.isConnected){event.preventDefault();opener.focus({preventScroll:true})}
  }}>
    <DialogTitle className="tw:sr-only">Tìm nhanh</DialogTitle>
    <DialogDescription className="tw:sr-only">Dùng phím mũi tên để chọn và Enter để mở.</DialogDescription>
    <Command shouldFilter={false} label="Tìm nhanh" loop>
      <CommandInput placeholder="Tìm trang, bài tập, cuộc thi, người dùng…" maxLength={80} value={query}
        onValueChange={value=>{if(value.trim()!==term){setFound(undefined);setError(false)}setQuery(value)}}/>
      <CommandList>
        {groups.map(([title,Icon,links])=>links.length>0&&<CommandGroup key={title} heading={title}>
          {links.map(([url,label])=><CommandItem key={url} value={url} onSelect={()=>{close();go(url)}}><Icon/>{label}</CommandItem>)}
        </CommandGroup>)}
        <div aria-live="polite" className="muted">{error?'Không thể tải kết quả. Hãy thử lại.':term&&!found?'Đang tìm…':
          groups.every(([, ,links])=>!links.length)?'Không có kết quả phù hợp.':''}</div>
      </CommandList>
      <div className="quick-keys"><span>↑ ↓ Chọn</span><span>↵ Mở</span><span>Esc Đóng</span></div>
    </Command>
  </DialogContent>
}

export function GlobalTools({pages}:{pages:Link[]}) {
  const [open,setOpen]=useState(false)
  const [choosing,choose]=useState(false)
  const {theme,resolvedTheme,setTheme}=useTheme()
  const Icon=theme==='system'?Monitor:resolvedTheme==='dark'?Moon:Sun
  useEffect(()=>{
    function shortcut(event:KeyboardEvent){
      if(event.defaultPrevented||event.isComposing||event.altKey||!(event.ctrlKey||event.metaKey)||event.key.toLowerCase()!=='k')return
      if((event.target as HTMLElement)?.closest('input,select,textarea,[contenteditable],.cm-editor')||
        document.querySelector('dialog[open],[role=dialog],[role=alertdialog],[role=menu]'))return
      event.preventDefault()
      setOpen(true)
    }
    const close=()=>{setOpen(false);choose(false)}
    const search=()=>setOpen(true)
    const themeMenu=()=>choose(true)
    window.addEventListener('ktdoj:search',search)
    window.addEventListener('ktdoj:theme',themeMenu)
    window.addEventListener('keydown',shortcut)
    window.addEventListener('hashchange',close)
    return ()=>{
      window.removeEventListener('keydown',shortcut)
      window.removeEventListener('hashchange',close)
      window.removeEventListener('ktdoj:search',search)
      window.removeEventListener('ktdoj:theme',themeMenu)
    }
  },[])
  return <>
    <Button className="quick-open" variant="ghost" size="icon" title="Tìm nhanh (Ctrl + K)" aria-label="Tìm nhanh" aria-keyshortcuts="Control+k Meta+k" onClick={()=>setOpen(true)}><Search/></Button>
    <Dialog open={open} onOpenChange={setOpen}>{open&&<SearchBox pages={pages} close={()=>setOpen(false)}/>}</Dialog>
    <DropdownMenu open={choosing} onOpenChange={choose}>
      <DropdownMenuTrigger asChild><Button variant="ghost" className="theme-open" size="icon" title="Giao diện" aria-label="Giao diện"><Icon/></Button></DropdownMenuTrigger>
      <DropdownMenuContent align="end" aria-label="Chọn giao diện">
        <DropdownMenuRadioGroup value={theme} onValueChange={setTheme}>
          <DropdownMenuRadioItem value="light"><Sun/>Sáng</DropdownMenuRadioItem>
          <DropdownMenuRadioItem value="dark"><Moon/>Tối</DropdownMenuRadioItem>
          <DropdownMenuRadioItem value="system"><Monitor/>Theo hệ thống</DropdownMenuRadioItem>
        </DropdownMenuRadioGroup>
      </DropdownMenuContent>
    </DropdownMenu>
  </>
}
