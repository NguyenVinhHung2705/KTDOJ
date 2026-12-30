import {Button as UiButton} from '@/components/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/components/ui/dropdown-menu'
import { useEffect, useRef, useState, useSyncExternalStore, Suspense, lazy, type ReactElement } from 'react'
import { createRoot } from 'react-dom/client'
import { BookOpen, Boxes, ChartNoAxesColumn, ChevronDown, History, LogOut,
  Menu, Route, Server, Settings, Trophy, Users, X, UserRound, PanelTop, Send,
  Bookmark, Library } from 'lucide-react'
import '@fontsource/be-vietnam-pro/400.css'
import '@fontsource/be-vietnam-pro/500.css'
import '@fontsource/be-vietnam-pro/600.css'
import '@fontsource/be-vietnam-pro/700.css'
import { ThemeProvider, useTheme } from 'next-themes'
import { GlobalTools, ThemeSwitch } from './components/GlobalTools'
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

function mediaQuery(query:string) {
  const media=matchMedia(query)
  const subscribe=(update:()=>void)=>{
    media.addEventListener('change',update)
    return ()=>media.removeEventListener('change',update)
  }
  return ()=>useSyncExternalStore(subscribe,()=>media.matches)
}
const useCompactNav=mediaQuery('(max-width:980px)')
const useMobileTools=mediaQuery('(max-width:760px)')

function Brand() {
  return <a href="#/problems" className="brand" aria-label="KTDOJ · Trang chủ">
    <img src="/logo.jpg" width="48" height="48" alt=""/>
    <span>KTDOJ<small>Trường Đại học Kiến trúc Đà Nẵng</small></span>
  </a>
}

function App() {
  const [path,setPath] = useState(location.hash)
  const {user,ready,refresh,signout,err,expired,dismiss}=useBrowserSession()
  const [menu,setMenu]=useState<'account'|'links'|null>(null)
  const compact=useCompactNav()
  const mobile=useMobileTools()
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
    function route() { setPath(location.hash); setMenu(null); window.scrollTo(0,0) }
    window.addEventListener('hashchange',route)
    return ()=>window.removeEventListener('hashchange',route)
  },[])
  useEffect(()=>{setMenu(null)},[user?.id,compact,mobile])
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
    if(await signout()){ setMenu(null); go('problems') }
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
  const login = <UiButton variant="ghost" size="sm" className="login-btn" onClick={requireLogin}>Đăng nhập</UiButton>
  function siteMenu(id:'account'|'links',trigger:ReactElement){
    return <DropdownMenu open={menu===id} onOpenChange={open=>setMenu(open?id:null)}>
      <DropdownMenuTrigger asChild aria-controls={menu===id?'site-menu':undefined}>{trigger}</DropdownMenuTrigger>
      <DropdownMenuContent className="dropmenu" align="end" sideOffset={8} collisionPadding={12}
        id="site-menu" aria-label="Danh mục và tài khoản" loop
        onCloseAutoFocus={e=>{if(location.hash!==path)e.preventDefault()}}>
        {solving&&mobile&&<>
          <DropdownMenuItem onSelect={()=>requestAnimationFrame(()=>window.dispatchEvent(new Event('ktdoj:search')))}>Tìm nhanh</DropdownMenuItem>
          <ThemeSwitch inMenu/>
          <DropdownMenuSeparator/>
        </>}
        {(compact||solving)&&<>
          {nav.map(([href,title,Icon])=><DropdownMenuItem key={href} asChild>
            <a href={'#/'+href} aria-current={active===href?'page':undefined}><Icon/>{title}</a>
          </DropdownMenuItem>)}
          <DropdownMenuSeparator/>
        </>}
        {user&&<>
          <DropdownMenuItem asChild><a href={'#/profile/'+user.username}><UserRound/>Hồ sơ công khai</a></DropdownMenuItem>
          <DropdownMenuItem asChild><a href="#/problems?saved=1"><Bookmark/>Bài đã lưu</a></DropdownMenuItem>
          <DropdownMenuItem asChild><a href="#/submissions?mine=1"><History/>Bài nộp của tôi</a></DropdownMenuItem>
        </>}
        <DropdownMenuItem asChild><a href="#/teams"><Users/>Đội của tôi</a></DropdownMenuItem>
        <DropdownMenuItem asChild><a href="#/proposals"><Send/>Đề xuất bài</a></DropdownMenuItem>
        <DropdownMenuItem asChild><a href="#/status"><Server/>Máy chấm</a></DropdownMenuItem>
        {user?.staff&&<DropdownMenuItem asChild><a href="#/manage"><PanelTop/>Quản trị</a></DropdownMenuItem>}
        {user&&<>
          <DropdownMenuSeparator/>
          <DropdownMenuItem asChild><a href="#/account"><Settings/>Tài khoản</a></DropdownMenuItem>
          <DropdownMenuItem onSelect={logout}><LogOut/>Đăng xuất</DropdownMenuItem>
        </>}
        {!user&&(mobile||solving)&&<DropdownMenuItem onSelect={()=>enter('register')}>Đăng ký</DropdownMenuItem>}
      </DropdownMenuContent>
    </DropdownMenu>
  }
  const content = <>
    {skip}
    <header className={solving?'app-header compact solve-header':'app-header site-head'}>
      <div className="shell top">
      <Brand/>
      {solving?<div id="solve-controls"/>:<nav className="topnav" aria-label="Điều hướng chính">{nav.map(([href,title])=>
        <a key={href} className={active===href?'active':''} aria-current={active===href?'page':undefined} href={'#/'+href}>{title}</a>)}</nav>}
      <div className="tools-row">
        {tools}
        {!user?<>{login}
          {!solving&&<UiButton variant="default" size="default" className="btn primary register" onClick={()=>enter('register')}>Đăng ký</UiButton>}</>:
          siteMenu('account',<UiButton variant="ghost" size="sm" className="identity" aria-label={user.username}>
            <Avatar name={user.username} url={user.avatar_url} compact/>
            <span>{user.username}</span><ChevronDown size={16}/></UiButton>)}
        {(!user||compact||solving)&&siteMenu('links',<UiButton variant="ghost" size="icon" aria-label="Danh mục"
          title="Danh mục" className="mobile-menu">{menu==='links'?<X/>:<Menu/>}<span>Danh mục</span></UiButton>)}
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
      <nav className="footer-links" aria-label="Liên kết cuối trang">
        <a href="#/submissions"><History size={16} aria-hidden="true"/>Bài nộp</a>
        <a href="#/teams"><Users size={16} aria-hidden="true"/>Đội thi</a>
        <a href="#/proposals"><Send size={16} aria-hidden="true"/>Đề xuất bài</a>
        <a href="#/status"><Server size={16} aria-hidden="true"/>Máy chấm</a>
      </nav>
    </div></footer>}
  </>
  return profile?<div className="pf-page" data-theme={dark?'dark':'light'}>{content}</div>:content
}
createRoot(document.getElementById('root')!).render(
  <ThemeProvider attribute={['class','data-theme']} storageKey="ktdoj:theme" defaultTheme="system">
    <TooltipProvider><App/><ConfirmHost/><Toaster position="bottom-right"/></TooltipProvider>
  </ThemeProvider>
)
