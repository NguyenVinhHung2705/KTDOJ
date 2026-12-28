import {Button as UiButton} from '@/components/ui/button'
import { useEffect, useRef, useState, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { BookOpen, Boxes, ChartNoAxesColumn, ChevronDown, History, LogOut,
  Menu, Route, Server, Settings, Trophy, Users, X, UserRound, PanelTop, Send,
  Bookmark, Library } from 'lucide-react'
import '@fontsource/be-vietnam-pro/400.css'
import '@fontsource/be-vietnam-pro/500.css'
import '@fontsource/be-vietnam-pro/600.css'
import '@fontsource/be-vietnam-pro/700.css'
import { ThemeProvider, useTheme } from 'next-themes'
import { GlobalTools } from './components/GlobalTools'
import { ConfirmHost } from './components/Confirm'
import { TooltipProvider } from './components/ui/tooltip'
import { Toaster } from './components/ui/sonner'
import './theme.css'
import './styles.css'
import './navigation.css'
import './features/ProfileShell.css'
import { Pending } from './Feedback'
import { go } from './api/client'
import { useBrowserSession } from './api/useBrowserSession'
import Account, { AuthPage, VerificationPage } from './features/Account'
import { Avatar } from './features/Avatar'

const Catalog = lazy(() => import('./features/Catalog'))
const Problem = lazy(() => import('./features/Problem'))
const Contests = lazy(() => import('./features/Contests'))
const Rankings = lazy(() => import('./features/Rankings'))
const UsersPage = lazy(() => import('./features/Users'))
const Profile = lazy(() => import('./features/Profile'))
const Visualize = lazy(() => import('./features/Visualize'))
const Learn = lazy(() => import('./features/Learn'))
const Submissions = lazy(() => import('./features/Submissions'))
const Tools = lazy(() => import('./features/Tools'))
const Manage = lazy(() => import('./features/Manage'))
const Knowledge = lazy(() => import('./features/Knowledge'))

const pages = { knowledge:Knowledge, problems:Catalog, problem:Problem, contests:Contests, invite:Contests, teams:Contests, learn:Learn,
  visualize:Visualize, rankings:Rankings, users:UsersPage, profile:Profile, account:Account, reset:Account, submissions:Submissions,
  submission:Submissions, status:Tools, manage:Manage, imports:Manage, proposals:Tools }
const nav = [['problems','Bài tập',BookOpen],['submissions','Bài nộp',History],['users','Người dùng',Users],['contests','Cuộc thi',Trophy],['visualize','Trực quan',Boxes],
  ['learn','Lộ trình',Route],['knowledge','Chia sẻ',Library],['rankings','Xếp hạng',ChartNoAxesColumn]] as const
const frequent=[nav[0],nav[5],nav[3],nav[1]]
const pageTitles:Record<string,string>={
  problems:'Kho bài tập',problem:'Giải bài',submission:'Kết quả bài nộp',login:'Đăng nhập',register:'Đăng ký',
  profile:'Hồ sơ',account:'Tài khoản',status:'Máy chấm',manage:'Quản trị',teams:'Đội thi',proposals:'Đề xuất bài',
  imports:'Nhập đề','forgot-password':'Quên mật khẩu',verify:'Xác minh email',resend:'Gửi lại email',reset:'Đặt lại mật khẩu'
}

function Brand() {
  return <a href="#/problems" className="brand" aria-label="KTDOJ · Trang chủ">
    <img src="/logo.jpg" width="48" height="48" alt=""/>
    <span>KTDOJ<small>Trường Đại học Kiến trúc Đà Nẵng</small></span>
  </a>
}

function App() {
  const [path,setPath] = useState(location.hash)
  const {user,ready,refresh,signout,err,expired,dismiss}=useBrowserSession()
  const [menu,setMenu] = useState(false)
  const trigger = useRef<HTMLButtonElement|null>(null)
  const dropdown = useRef<HTMLDivElement>(null)
  function toggleMenu(button:HTMLButtonElement){
    trigger.current=button
    setMenu(!menu)
  }
  useEffect(()=>{
    if(!menu)return
    const panel=dropdown.current!
    const links=Array.from(panel.querySelectorAll<HTMLElement>('a,button')).filter(el=>el.offsetWidth)
    links[0]?.focus({preventScroll:true})
    function closeOutside(event:FocusEvent){
      if(event.target instanceof Node&&!panel.parentElement?.contains(event.target))setMenu(false)
    }
    function keydown(event:KeyboardEvent){
      if(event.key==='Escape'){
        event.preventDefault()
        setMenu(false)
        trigger.current?.focus()
      }else if(event.key==='Home'||event.key==='End'){
        event.preventDefault()
        links[event.key==='Home'?0:links.length-1]?.focus()
      }else if(event.key==='ArrowDown'||event.key==='ArrowUp'){
        event.preventDefault()
        const index=links.indexOf(document.activeElement as HTMLElement)
        links[(index+(event.key==='ArrowDown'?1:-1)+links.length)%links.length]?.focus()
      }
    }
    document.addEventListener('focusin',closeOutside)
    document.addEventListener('keydown',keydown)
    return ()=>{document.removeEventListener('focusin',closeOutside);document.removeEventListener('keydown',keydown)}
  },[menu])
  const {resolvedTheme}=useTheme()
  const dark=resolvedTheme==='dark'
  const tools=<GlobalTools key={user?.id} pages={[
    ...nav.map(([url,title])=>[url,title] as const), ['status','Máy chấm'],['teams','Đội thi'],['proposals','Đề xuất bài'],
    ...(user?([['profile/'+encodeURIComponent(user.username),'Hồ sơ của tôi'],['account','Tài khoản'],['problems?saved=1','Bài đã lưu'],['submissions?mine=1','Bài nộp của tôi']] as const):([['login','Đăng nhập'],['register','Đăng ký']] as const)),
    ...(user?.staff?([['manage','Quản trị'],['imports','Nhập đề']] as const):[]),
  ]}/>
  const parts = path.split('?')[0].replace(/^#\/?/,'').split('/').map(x=>{try {return decodeURIComponent(x)}catch{return x}})
  const key = (parts[0] || 'problems') as keyof typeof pages
  const Page = Object.hasOwn(pages,key) ? pages[key] : Catalog
  const active = key==='problem'?'problems':key==='submission'?'submissions':key==='teams'||key==='invite'?'contests':key==='profile'?'rankings':key
  useEffect(()=>{
    const name=pageTitles[key]||nav.find(([href])=>href===key)?.[1]||'Luyện tập thuật toán'
    document.title=(key==='problem'&&parts[1]?parts[1]+' · ':'')+name+' · KTDOJ'
  },[path])
  useEffect(()=>{
    function route() { setPath(location.hash); setMenu(false); window.scrollTo(0,0) }
    window.addEventListener('hashchange',route)
    return ()=>window.removeEventListener('hashchange',route)
  },[])
  useEffect(()=>{setMenu(false)},[user?.id])
  const verification = ['verify','resend'].includes(key)
  const authPage = verification || ['login','register','forgot-password'].includes(key)
  const previousRoute=useRef(path)
  useEffect(()=>{
    if(previousRoute.current===path)return
    previousRoute.current=path
    const main=document.getElementById('main')
    if(main&&!main.contains(document.activeElement))main.focus({preventScroll:true})
  },[path])
  const next = parts[0]==='verify' ? 'problems' : authPage ? parts[1] : path.slice(2)
  const nextPage = next?.split(/[/?]/)[0]
  const destination = nextPage && Object.hasOwn(pages,nextPage) && nextPage!=='reset' ? next : 'problems'
  const enter = (mode:string)=>go(mode+'/'+encodeURIComponent(destination))
  const requireLogin = ()=>enter('login')
  useEffect(()=>{
    if(authPage && !verification && user) location.replace('#/'+destination)
  },[authPage,verification,user,destination])
  const logout = async()=> {
    if(await signout()){ setMenu(false); go('problems') }
  }
  const skip=<a className="skip" href="#main" onClick={e=>{e.preventDefault();document.getElementById('main')?.focus()}}>Đến nội dung</a>
  const connection=err&&<Pending error={err} retry={refresh}/>
  const loading=<Pending label={ready?'Đang tải trang…':'Đang kết nối KTDOJ…'}/>
  if(authPage) return <>
    {skip}
    <header className="app-header"><div className="shell top"><Brand/>
      <div className="tools-row">{tools}<a className="link" href={'#/'+destination}>Quay lại</a></div></div></header>
    <main id="main" tabIndex={-1} className="auth-main">
      {!ready&&loading}
      {ready&&(verification
        ? <VerificationPage key={path} token={parts[0]==='verify'?parts[1]:undefined} onLogin={()=>enter('login')}/>
        : !user&&<AuthPage key={path} mode={parts[0]} enter={enter} refresh={refresh} returnTo={destination}/>)}
      {connection}
    </main>
  </>
  const solving = key==='problem'
  const profile = key==='profile'
  const login = <UiButton variant="embedded" size="embedded" className="login-btn" onClick={requireLogin}>Đăng nhập</UiButton>
  const content = <>
    {skip}
    {menu&&<div className="menu-bg" onClick={()=>setMenu(false)}/>}
    <header className={solving?'app-header compact solve-header':'app-header site-head'}>
      <div className="shell top">
      <Brand/>
      {solving?<div id="solve-controls"/>:<nav className="topnav" aria-label="Điều hướng chính">{nav.map(([href,title])=>
        <a key={href} className={active===href?'active':''} aria-current={active===href?'page':undefined} href={'#/'+href}>{title}</a>)}</nav>}
      <div className="tools-row">
        {tools}
        {!user?<>{login}
          {!solving&&<UiButton variant="default" size="default" className="btn primary register" onClick={()=>enter('register')}>Đăng ký</UiButton>}</>:
          <UiButton variant="embedded" size="embedded" className="identity" onClick={e=>toggleMenu(e.currentTarget)} aria-controls={menu?'site-menu':undefined} aria-expanded={menu} aria-label={user.username}>
            <Avatar name={user.username} url={user.avatar_url} compact/>
            <span>{user.username}</span><ChevronDown size={16}/></UiButton>}
        <UiButton variant="embedded" size="embedded" aria-label="Danh mục" title="Danh mục" aria-controls={menu?'site-menu':undefined} aria-expanded={menu} className="mobile-menu" onClick={e=>toggleMenu(e.currentTarget)}>{menu?<X/>:<Menu/>}<span>Danh mục</span></UiButton>
        {menu&&<div className="dropmenu" role="navigation" aria-label="Danh mục và tài khoản" ref={dropdown} id="site-menu" onClick={()=>setMenu(false)}>
          {solving&&<><UiButton variant="embedded" size="embedded" className="solver-tool" onClick={()=>window.dispatchEvent(new Event('ktdoj:search'))}>Tìm nhanh</UiButton>
            <UiButton variant="embedded" size="embedded" className="solver-tool" onClick={()=>window.dispatchEvent(new Event('ktdoj:theme'))}>Giao diện</UiButton></>}
          {nav.map(([href,title,Icon])=><a key={href} className="narrow" href={'#/'+href} aria-current={active===href?'page':undefined}><Icon size={17}/>{title}</a>)}
          {user&&<a href={'#/profile/'+user.username}><UserRound size={17}/>Hồ sơ công khai</a>}
          {user&&<><a href="#/problems?saved=1"><Bookmark size={17}/>Bài đã lưu</a><a href="#/submissions?mine=1"><History size={17}/>Bài nộp của tôi</a></>}
          <a href="#/teams"><Users size={17}/>Đội của tôi</a>
          <a href="#/proposals"><Send size={17}/>Đề xuất bài</a>
          <a href="#/status"><Server size={17}/>Máy chấm</a>
          {user?.staff&&<a href="#/manage"><PanelTop size={17}/>Quản trị</a>}
          {user&&<><a href="#/account"><Settings size={17}/>Tài khoản</a>
            <UiButton variant="embedded" size="embedded" onClick={logout}><LogOut size={17}/>Đăng xuất</UiButton></>}
          {!user&&<UiButton variant="embedded" size="embedded" className="menu-register" onClick={()=>enter('register')}>Đăng ký</UiButton>}
        </div>}
      </div>
    </div></header>
    <main id="main" tabIndex={-1} className={'shell content '+(key==='problem'?'wide':key==='manage'||key==='imports'?'management':'')}>
      {expired&&!user&&<div className="notice row between" role="status">
        <span>Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại để tiếp tục.</span>
        <div className="row"><UiButton variant="link" size="default" className="link" onClick={requireLogin}>Đăng nhập lại</UiButton>
          <UiButton variant="ghost" size="icon" className="icon" aria-label="Đóng thông báo" onClick={dismiss}><X size={15}/></UiButton></div>
      </div>}
      {connection}
      <Suspense fallback={loading}>
        {!ready?loading:<Page key={path+':'+(user?.id??0)} {...{user,parts,requireLogin,refresh}}/>}
      </Suspense>
    </main>
    {!solving&&key!=='manage'&&key!=='imports'&&<nav className="mobile-dock" aria-label="Truy cập nhanh">
      {frequent.map(([href,title,Icon])=><a key={href} href={'#/'+href} aria-current={active===href?'page':undefined}>
        <Icon size={20}/>{title}
      </a>)}
    </nav>}
    {!profile&&!solving&&key!=='manage'&&key!=='imports'&&<footer className="site-footer"><div className="shell footer">
      <Brand/>
      <div className="row"><a href="#/submissions">Bài nộp</a><a href="#/teams">Đội thi</a><a href="#/proposals">Đề xuất bài</a><a href="#/status"><Server size={15}/>Máy chấm</a></div>
    </div></footer>}
  </>
  return profile?<div className="pf-page" data-theme={dark?'dark':'light'}>{content}</div>:content
}
createRoot(document.getElementById('root')!).render(
  <ThemeProvider attribute={['class','data-theme']} storageKey="ktdoj:theme" defaultTheme="system" disableTransitionOnChange>
    <TooltipProvider><App/><ConfirmHost/><Toaster position="bottom-right"/></TooltipProvider>
  </ThemeProvider>
)
