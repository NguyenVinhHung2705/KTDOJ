import { useEffect, useRef, useState, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { BookOpen, Boxes, ChartNoAxesColumn, ChevronDown, History, LogOut,
  Menu, Route, Server, Settings, Trophy, Users, X, UserRound, PanelTop, Send,
  Bookmark, Moon, Sun, Library } from 'lucide-react'
import '@fontsource/be-vietnam-pro/400.css'
import '@fontsource/be-vietnam-pro/500.css'
import '@fontsource/be-vietnam-pro/600.css'
import '@fontsource/be-vietnam-pro/700.css'
import './styles.css'
import './navigation.css'
import './features/Profile.css'
import { go } from './api/client'
import { useBrowserSession } from './api/useBrowserSession'
import Account, { AuthPage, VerificationPage } from './features/Account'
import { Avatar } from './features/Avatar'
import Catalog from './features/Catalog'

const Problem = lazy(() => import('./features/Problem'))
const Contests = lazy(() => import('./features/Contests'))
const Rankings = lazy(() => import('./features/Rankings'))
const UsersPage = lazy(() => import('./features/Users'))
const Profile = lazy(() => import('./features/Profile'))
const Visualize = lazy(() => import('./features/Visualize'))
const Learn = lazy(() => import('./features/Learn'))
const Submissions = lazy(() => import('./features/Submissions'))
const Imports = lazy(() => import('./features/Imports'))
const Tools = lazy(() => import('./features/Tools'))
const Manage = lazy(() => import('./features/Manage'))
const Knowledge = lazy(() => import('./features/Knowledge'))

const pages = { knowledge:Knowledge, problems:Catalog, problem:Problem, contests:Contests, invite:Contests, teams:Contests, learn:Learn,
  visualize:Visualize, rankings:Rankings, users:UsersPage, profile:Profile, account:Account, reset:Account, submissions:Submissions,
  submission:Submissions, status:Tools, manage:Manage, imports:Imports, proposals:Tools }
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
  const [dark,setDark]=useState(()=>{
    try {return (localStorage.getItem('ktdoj:profile-theme')??(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'))==='dark'}
    catch {return false}
  })
  function toggleTheme(){
    setDark(!dark)
    try {localStorage.setItem('ktdoj:profile-theme',dark?'light':'dark')}catch { /* Only this visit. */ }
  }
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
  if(authPage) return <>
    <header className="app-header"><div className="shell top"><Brand/>
      <a className="link" href={'#/'+destination}>Quay lại</a></div></header>
    <main className="auth-main">
      {ready&&(verification
        ? <VerificationPage key={path} token={parts[0]==='verify'?parts[1]:undefined} onLogin={()=>enter('login')}/>
        : !user&&<AuthPage key={path} mode={parts[0]} enter={enter} refresh={refresh} returnTo={destination}/>)}
      {err&&<div className="error">{err} <button onClick={refresh}>Thử lại</button></div>}
    </main>
  </>
  const solving = key==='problem'
  const profile = key==='profile'
  const login = <button className="login-btn" onClick={requireLogin}>Đăng nhập</button>
  const content = <>
    <a className="skip" href="#main" onClick={e=>{e.preventDefault();document.getElementById('main')?.focus()}}>Đến nội dung</a>
    {menu&&<div className="menu-bg" onClick={()=>setMenu(false)}/>}
    <header className={solving?'app-header compact solve-header':profile?'app-header compact':'app-header site-head'}>
      <div className="shell top">
      <Brand/>
      {solving?<div id="solve-controls"/>:profile?<aside className="pf-side">
        <Brand/>
        <nav aria-label="Điều hướng chính">
          {nav.map(([href,title,Icon])=>{
            const LinkIcon=href==='knowledge'?Library:Icon
            return <a key={href} href={'#/'+href} title={title}><LinkIcon size={18}/>{title}</a>
          })}
        </nav>
        {user&&<nav aria-label="Cá nhân">
          <strong>Cá nhân</strong>
          <a href={'#/profile/'+encodeURIComponent(user.username)} title="Hồ sơ của tôi" aria-current={parts[1]?.toLowerCase()===user.username.toLowerCase()?'page':undefined}><UserRound size={18}/>Hồ sơ của tôi</a>
          <a href="#/problems?saved=1" title="Bài đã lưu"><Bookmark size={18}/>Bài đã lưu</a>
          <a href="#/submissions?mine=1" title="Bài nộp của tôi"><History size={18}/>Bài nộp của tôi</a>
          <a href="#/teams" title="Đội của tôi"><Users size={18}/>Đội của tôi</a>
        </nav>}
        <nav aria-label="Tiện ích">
          <a href="#/proposals" title="Đề xuất bài"><Send size={17}/>Đề xuất bài</a>
          <a href="#/status" title="Máy chấm"><Server size={17}/>Máy chấm</a>
        </nav>
      </aside>:<nav className="topnav" aria-label="Điều hướng chính">{nav.map(([href,title])=>
        <a key={href} className={active===href?'active':''} aria-current={active===href?'page':undefined} href={'#/'+href}>{title}</a>)}</nav>}
      <div className="tools-row">
        {profile&&<button aria-label={dark?'Giao diện sáng':'Giao diện tối'} title={dark?'Giao diện sáng':'Giao diện tối'}
          className="icon" onClick={toggleTheme}>{dark?<Sun size={18}/>:<Moon size={18}/>}</button>}
        {!user?<>{login}
          {!solving&&<button className="btn primary register" onClick={()=>enter('register')}>Đăng ký</button>}</>:
          <button className="identity" onClick={e=>toggleMenu(e.currentTarget)} aria-controls={menu?'site-menu':undefined} aria-expanded={menu} aria-label={user.username}>
            <Avatar name={user.username} url={user.avatar_url} compact/>
            <span>{user.username}</span><ChevronDown size={16}/></button>}
        <button aria-label="Danh mục" title="Danh mục" aria-controls={menu?'site-menu':undefined} aria-expanded={menu} className="mobile-menu" onClick={e=>toggleMenu(e.currentTarget)}>{menu?<X/>:<Menu/>}<span>Danh mục</span></button>
        {menu&&<div className="dropmenu" ref={dropdown} id="site-menu" onClick={()=>setMenu(false)}>
          {nav.map(([href,title,Icon])=><a key={href} className="narrow" href={'#/'+href} aria-current={active===href?'page':undefined}><Icon size={17}/>{title}</a>)}
          {user&&<a href={'#/profile/'+user.username}><UserRound size={17}/>Hồ sơ công khai</a>}
          <a href="#/teams"><Users size={17}/>Đội của tôi</a>
          <a href="#/proposals"><Send size={17}/>Đề xuất bài</a>
          <a href="#/status"><Server size={17}/>Máy chấm</a>
          {user?.staff&&<a href="#/manage"><PanelTop size={17}/>Quản trị</a>}
          {user&&<><a href="#/account"><Settings size={17}/>Tài khoản</a>
            <button onClick={logout}><LogOut size={17}/>Đăng xuất</button></>}
          {!user&&<button className="menu-register" onClick={()=>enter('register')}>Đăng ký</button>}
        </div>}
      </div>
    </div></header>
    <main id="main" tabIndex={-1} className={'shell content '+(key==='problem'?'wide':'')}>
      {expired&&!user&&<div className="notice row between" role="status">
        <span>Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại để tiếp tục.</span>
        <div className="row"><button className="link" onClick={requireLogin}>Đăng nhập lại</button>
          <button className="icon" aria-label="Đóng thông báo" onClick={dismiss}><X size={15}/></button></div>
      </div>}
      {err&&<p className="error">{err} <button className="link" onClick={refresh}>Thử lại</button></p>}
      <Suspense fallback={<div className="empty">Đang tải…</div>}>
        {ready&&<Page key={path+':'+(user?.id??0)} {...{user,parts,requireLogin,refresh}}/>}
      </Suspense>
    </main>
    {!profile&&!solving&&<nav className="mobile-dock" aria-label="Truy cập nhanh">
      {frequent.map(([href,title,Icon])=><a key={href} href={'#/'+href} aria-current={active===href?'page':undefined}>
        <Icon size={20}/>{title}
      </a>)}
    </nav>}
    {!profile&&!solving&&<footer className="site-footer"><div className="shell footer">
      <Brand/>
      <div className="row"><a href="#/submissions">Bài nộp</a><a href="#/teams">Đội thi</a><a href="#/proposals">Đề xuất bài</a><a href="#/status"><Server size={15}/>Máy chấm</a></div>
    </div></footer>}
  </>
  return profile?<div className="pf-page" data-theme={dark?'dark':'light'}>{content}</div>:content
}
createRoot(document.getElementById('root')!).render(<App/>)
