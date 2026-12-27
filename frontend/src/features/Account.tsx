import { useEffect, useState, type FormEvent } from 'react'
import { Eye, EyeOff, LogOut, ShieldCheck, Contact } from 'lucide-react'
import { api, type PageProps } from '../api/client'
import { AvatarEditor } from './Avatar'

function Secret({name,label,current=false}:{name:string;label:string;current?:boolean}) {
  const [show,setShow]=useState(false)
  return <label className="field">{label}
    <span className="secret">
      <input name={name} type={show?'text':'password'} autoComplete={current?'current-password':'new-password'}
        minLength={current?undefined:8} maxLength={256} required placeholder={!current&&name==='password'?'Ít nhất 8 ký tự':undefined}/>
      <button type="button" className="icon" aria-label={(show?'Ẩn ':'Hiện ')+label.toLowerCase()} aria-pressed={show}
        onClick={()=>setShow(!show)}>{show?<EyeOff size={18}/>:<Eye size={18}/>}</button>
    </span>
  </label>
}

function Passwords() {
  return <>
    <Secret name="password" label="Mật khẩu mới"/>
    <Secret name="confirm" label="Xác nhận mật khẩu"/>
  </>
}

type Pending = {email:string; detail?:string}

export function VerificationPage({token, pending, onLogin}:{
  token?:string; pending?:Pending; onLogin:()=>void
}) {
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [notice,setNotice]=useState(pending?.detail || '')
  const [resending,setResending]=useState(!token)
  const [verified,setVerified]=useState(false)
  useEffect(()=>{
    if(!verified)return
    const timer=window.setTimeout(()=>window.location.replace('#/login'),1500)
    return ()=>window.clearTimeout(timer)
  },[verified])
  const [retryAt,setRetryAt]=useState(()=>pending ? Date.now()+60000 : 0)
  const [seconds,setSeconds]=useState(pending ? 60 : 0)
  useEffect(()=>{
    if(!retryAt)return
    const timer=window.setInterval(()=>{
      const left=Math.max(0,Math.ceil((retryAt-Date.now())/1000))
      setSeconds(left)
      if(!left)window.clearInterval(timer)
    },500)
    return ()=>window.clearInterval(timer)
  },[retryAt])

  async function submit(event:FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if(busy||seconds>0)return
    setBusy(true)
    setError('')
    setNotice('')
    try{
      if(resending){
        const email=pending?.email||new FormData(event.currentTarget).get('email')
        const response=await api('register/resend',{email})
        setNotice(response.detail)
        setSeconds(60)
        setRetryAt(Date.now()+60000)
      }else{
        await api('register/verify',{token})
        setVerified(true)
        window.history.replaceState(null,'','#/login/verified')
      }
    }catch(err){
      setError((err as Error).message)
    }finally{setBusy(false)}
  }

  return <form className="auth-page card stack" onSubmit={submit} aria-busy={busy}>
    <img className="school-logo" src="/logo.jpg" width="62" height="62" alt="KTDOJ"/>
    <h1>{verified?'Đã xác thực email':resending?'Xác thực email':'Xác thực tài khoản'}</h1>
    {verified?<p role="status">Tài khoản của bạn đã được kích hoạt.</p>:<>
      {pending?<p>Kiểm tra hộp thư <strong style={{overflowWrap:'anywhere'}}>{pending.email}</strong> và thư rác. Liên kết có hiệu lực 5 phút.</p>:
        resending?<label className="field">Email đăng ký<input name="email" type="email" autoComplete="email" required/></label>:
          <p>Bấm xác nhận để kích hoạt tài khoản KTDOJ. Liên kết có hiệu lực 5 phút và chỉ dùng được một lần.</p>}
      {error&&<div role="alert" className="error">{error}</div>}
      {notice&&<div role="status" className="notice">{notice}</div>}
      <button type="submit" className="btn primary" disabled={busy||seconds>0}>
        {busy?'Đang xử lý…':!resending?'Xác nhận':seconds?'Gửi lại sau '+seconds+' giây':'Gửi lại email'}
      </button>
      {!resending&&<button type="button" className="link" disabled={busy} onClick={()=>{setError('');setResending(true)}}>Yêu cầu liên kết mới</button>}
    </>}
    <button className={verified?'btn primary':'link'} type="button" onClick={onLogin}>Đăng nhập</button>
  </form>
}

export function AuthPage({mode,enter,refresh,returnTo}:{mode:string;enter:(mode:string)=>void;refresh:()=>void;returnTo:string}) {
  const [err,msg]=useState(''), [notice,note]=useState(''), [busy,setBusy]=useState(false)
  const [pending,setPending]=useState<Pending>()
  if(pending)return <VerificationPage pending={pending} onLogin={()=>enter('login')}/>
  const login=mode==='login', forgot=mode==='forgot-password'
  const title=login?'Đăng nhập':forgot?'Quên mật khẩu':'Đăng ký'
  const submit=async(e:FormEvent<HTMLFormElement>)=>{
    e.preventDefault()
    if(busy)return
    const form=new FormData(e.currentTarget)
    if(mode==='register'&&form.get('password')!==form.get('confirm'))return msg('Mật khẩu xác nhận chưa khớp.')
    msg('');note('');setBusy(true)
    const start=performance.now()
    try{
      const result=await api(forgot?'password/forgot':mode,Object.fromEntries(form))
      if(forgot)note(result.detail)
      else if(result.pending)setPending(result)
      else {
        if(login)await new Promise(resolve=>setTimeout(resolve,Math.max(0,800-(performance.now()-start))))
        await refresh()
      }
    }catch(e){msg((e as Error).message)}finally{setBusy(false)}
  }
  return <form className="auth-page card stack" onSubmit={submit} aria-busy={busy}>
    <img className="school-logo" src="/logo.jpg" width="62" height="62" alt="KTDOJ"/>
    <h1>{title}</h1>
    {login&&returnTo.startsWith('problem/')&&<p className="auth-context">Sau khi đăng nhập, bạn sẽ quay lại bài <b>{returnTo.split(/[/?]/)[1]}</b> để viết mã và nộp bài.</p>}
    {!forgot&&<label className="field">Tên đăng nhập<input autoFocus name="username" autoComplete="username" required maxLength={login?150:32}/></label>}
    {!login&&<label className="field">Email<input autoFocus={forgot} name="email" type="email" autoComplete="email" required/></label>}
    {mode==='register'&&<Passwords/>}
    {login&&<><Secret name="password" label="Mật khẩu" current/>
      <button type="button" disabled={busy} className="link forgot" onClick={()=>enter('forgot-password')}>Quên mật khẩu?</button></>}
    {err&&<div role="alert" className="error">{err}</div>}
    {notice&&<div role="status" className="notice">{notice}</div>}
    <button type="submit" disabled={busy} className="btn primary" aria-live="polite">
      {busy?<><i className="spinner"/>{login?'Đang đăng nhập…':forgot?'Đang gửi…':'Đang tạo tài khoản…'}</>:forgot?'Gửi liên kết khôi phục':title}
    </button>
    {login&&<button type="button" disabled={busy} className="link" onClick={()=>enter('resend')}>Gửi lại email xác thực</button>}
    <button type="button" disabled={busy} className="link" onClick={()=>enter(login?'register':'login')}>
      {login?'Chưa có tài khoản? Đăng ký':'Quay lại đăng nhập'}
    </button>
  </form>
}

export default function Account({parts,user,refresh,requireLogin}:PageProps) {
  const reset = parts[0]==='reset'
  const [err,msg] = useState(''), [ok,note] = useState('')
  const submit=(path:string)=>async (e:FormEvent<HTMLFormElement>)=>{
    e.preventDefault()
    const form = e.currentTarget
    msg(''); note('')
    try {
      await api(path, {...Object.fromEntries(new FormData(form)),...(reset?{uid:parts[1],token:parts[2]}:{})})
      refresh()
      if(path==='account/profile') note('Đã lưu hồ sơ.')
      else {form.reset(); note('Đã đổi mật khẩu. Vui lòng đăng nhập lại.')}
    }catch(e){msg((e as Error).message)}
  }
  return <div className="stack" style={{maxWidth:660,margin:'auto'}}>
    <h1>{reset?'Đặt lại mật khẩu':'Tài khoản'}</h1>
    {ok&&<p role="status" className="notice">{ok}</p>}
    {!user&&!reset&&<button className="btn primary" onClick={requireLogin}><LogOut size={16}/>Đăng nhập</button>}
    {user&&!reset&&<form className="card stack" onSubmit={submit('account/profile')}>
      <h2 className="row"><Contact/> Hồ sơ của bạn</h2>
      <AvatarEditor user={user} refresh={refresh} showLabel/>
      <div className="muted">{user.username} · {user.email}</div>
      <label className="field">Tên hiển thị<input name="name" defaultValue={user.name} maxLength={150}/></label>
      <label className="field">Giới thiệu<textarea name="bio" defaultValue={user.bio} rows={3} maxLength={350}/></label>
      <button className="btn primary">Lưu hồ sơ</button>
    </form>}
    {(user||reset)&&<form className="card stack" onSubmit={submit(reset?'password/reset':'account/password')}>
      <h2 className="row"><ShieldCheck/>Bảo mật</h2>
      {!reset&&<label className="field">Mật khẩu hiện tại<input name="current_password" type="password" required autoComplete="current-password"/></label>}
      <Passwords/><button className="btn">Đổi mật khẩu</button>
    </form>}
    {err&&<p className="error" role="alert">{err}</p>}
  </div>
}
