import { useEffect, useState, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { BookOpen, Boxes, ChartNoAxesColumn, ChevronDown, History, LogOut,
  Menu, Route, Server, Settings, Trophy, Users, X, UserRound, PanelTop, Send } from 'lucide-react'
import '@fontsource/be-vietnam-pro/400.css'
import '@fontsource/be-vietnam-pro/500.css'
import '@fontsource/be-vietnam-pro/600.css'
import '@fontsource/be-vietnam-pro/700.css'
import './styles.css'
import { go } from './api/client'
import { useBrowserSession } from './api/useBrowserSession'
import Account, { AuthPage, VerificationPage } from './features/Account'
import Catalog from './features/Catalog'

const Problem = lazy(() => import('./features/Problem'))
const Contests = lazy(() => import('./features/Contests'))
const Rankings = lazy(() => import('./features/Rankings'))
const Visualize = lazy(() => import('./features/Visualize'))
const Learn = lazy(() => import('./features/Learn'))
const Submissions = lazy(() => import('./features/Submissions'))
const Imports = lazy(() => import('./features/Imports'))
const Tools = lazy(() => import('./features/Tools'))

const pages = { problems:Catalog, problem:Problem, contests:Contests, teams:Contests, learn:Learn,
  visualize:Visualize, rankings:Rankings, profile:Rankings, account:Account, reset:Account, submissions:Submissions,
  submission:Submissions, status:Tools, manage:Tools, imports:Imports, proposals:Tools }
const nav = [['problems','Bài tập',BookOpen],['contests','Cuộc thi',Trophy],['visualize','Trực quan',Boxes],
  ['learn','Lộ trình',Route],['rankings','Xếp hạng',ChartNoAxesColumn]] as const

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
  const parts = path.replace(/^#\/?/,'').split('/').map(x=>{try {return decodeURIComponent(x)}catch{return x}})
  const key = (parts[0] || 'problems') as keyof typeof pages
  const Page = Object.hasOwn(pages,key) ? pages[key] : Catalog
  const active = key==='problem'?'problems':key==='teams'?'contests':key==='profile'?'rankings':key
  useEffect(()=>{
    function route() { setPath(location.hash); setMenu(false); window.scrollTo(0,0) }
    function escape(e:KeyboardEvent) {if(e.key==='Escape') {setMenu(false)}}
    window.addEventListener('hashchange',route)
    window.addEventListener('keydown',escape)
    return ()=>{window.removeEventListener('hashchange',route); window.removeEventListener('keydown',escape)}
  },[])
  useEffect(()=>{setMenu(false)},[user?.id])
  const verification = ['verify','resend'].includes(key)
  const authPage = verification || ['login','register','forgot-password'].includes(key)
  const next = parts[0]==='verify' ? 'problems' : authPage ? parts[1] : path.slice(2)
  const nextPage = next?.split('/')[0]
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
        : !user&&<AuthPage key={path} mode={parts[0]} enter={enter} refresh={refresh}/>)}
      {err&&<div className="error">{err} <button onClick={refresh}>Thử lại</button></div>}
    </main>
  </>
  const solving = key==='problem'
  const login = <button className="login-btn" onClick={requireLogin}>Đăng nhập</button>
  return <>
    <a className="skip" href="#main" onClick={e=>{e.preventDefault();document.getElementById('main')?.focus()}}>Đến nội dung</a>
    {menu&&<div className="menu-bg" onClick={()=>setMenu(false)}/>}
    <header className={solving?'app-header compact':'app-header'}>
      {!solving&&<div className="utility"><nav className="shell" aria-label="Tiện ích">
        <a href="#/submissions">Bài nộp</a>
        <a href="#/teams">Đội thi</a>
        <a href="#/proposals">Đề xuất bài</a>
        <a href="#/status"><Server size={14}/> Máy chấm</a>
        {!user&&login}
      </nav></div>}
      <div className="shell top">
      <Brand/>
      <nav className="topnav" aria-label="Điều hướng chính">{nav.map(([href,title])=>
        <a key={href} className={active===href?'active':''} aria-current={active===href?'page':undefined} href={'#/'+href}>{title}</a>)}</nav>
      <div className="tools-row">
        {!user?<>{solving&&login}
          <button className="btn primary register" onClick={()=>enter('register')}>Đăng ký</button></>:
          <button className="identity" onClick={()=>setMenu(!menu)} aria-expanded={menu}>
            <span className="avatar">{user.username[0].toUpperCase()}</span>
            <span>{user.username}</span><ChevronDown size={16}/></button>}
        <button aria-label="Danh mục" aria-expanded={menu} className="mobile-menu" onClick={()=>setMenu(!menu)}>{menu?<X/>:<Menu/>}<span>Menu</span></button>
        {menu&&<div className="dropmenu" onClick={()=>setMenu(false)}>
          {nav.map(([href,title,Icon])=><a key={href} className="narrow" href={'#/'+href}><Icon size={17}/>{title}</a>)}
          {user&&<a href={'#/profile/'+user.username}><UserRound size={17}/>Hồ sơ công khai</a>}
          <a href="#/submissions"><History size={17}/>Bài nộp</a>
          <a href="#/teams"><Users size={17}/>Đội của tôi</a>
          <a href="#/proposals"><Send size={17}/>Đề xuất bài</a>
          <a href="#/status"><Server size={17}/>Máy chấm</a>
          {user?.staff&&<a href="#/manage"><PanelTop size={17}/>Quản trị</a>}
          {user&&<><a href="#/account"><Settings size={17}/>Tài khoản</a>
            <button onClick={logout}><LogOut size={17}/>Đăng xuất</button></>}
          {!user&&<><button onClick={requireLogin}>Đăng nhập</button>
            <button onClick={()=>enter('register')}>Đăng ký</button></>}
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
    <footer className="site-footer"><div className="shell footer">
      <Brand/>
      <div className="row"><a href="#/submissions">Bài nộp</a><a href="#/teams">Đội thi</a><a href="#/proposals">Đề xuất bài</a><a href="#/status"><Server size={15}/>Máy chấm</a></div>
    </div></footer>
  </>
}
createRoot(document.getElementById('root')!).render(<App/>)
