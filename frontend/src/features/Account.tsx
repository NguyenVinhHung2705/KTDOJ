import {Input as UiInput} from '@/components/ui/input'
import {Button as UiButton} from '@/components/ui/button'
import {Textarea as UiTextarea} from '@/components/ui/textarea'
import { useEffect, useState, useId, type FormEvent } from 'react'
import { Eye, EyeOff, LogIn, ShieldCheck, Contact } from 'lucide-react'
import { api, type PageProps } from '../api/client'
import { AvatarEditor } from './Avatar'

function Secret({name,label,current=false}:{name:string;label:string;current?:boolean}) {
  const [show,setShow]=useState(false)
  const id=useId()
  return <div className="field"><label htmlFor={id}>{label}</label>
    <span className="secret">
      <UiInput id={id} name={name} type={show?'text':'password'} autoComplete={current?'current-password':'new-password'}
        minLength={current?undefined:8} maxLength={256} required placeholder={!current&&name==='password'?'Ít nhất 8 ký tự':undefined}/>
      <UiButton variant="ghost" size="icon" type="button" className="icon" aria-label={(show?'Ẩn ':'Hiện ')+label.toLowerCase()} aria-pressed={show}
        onClick={()=>setShow(!show)}>{show?<EyeOff size={18}/>:<Eye size={18}/>}</UiButton>
    </span>
  </div>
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
    <div className="auth-heading">
      <img className="school-logo" src="/logo.jpg" width="46" height="46" alt=""/>
      <h1>{verified?'Đã xác thực email':resending?'Xác thực email':'Xác thực tài khoản'}</h1>
    </div>
    {verified?<p role="status">Tài khoản của bạn đã được kích hoạt.</p>:<>
      {pending?<p>Kiểm tra hộp thư <strong style={{overflowWrap:'anywhere'}}>{pending.email}</strong> và thư rác. Liên kết có hiệu lực 5 phút.</p>:
        resending?<label className="field">Email đăng ký<UiInput name="email" type="email" autoComplete="email" required/></label>:
          <p>Bấm xác nhận để kích hoạt tài khoản KTDOJ. Liên kết có hiệu lực 5 phút và chỉ dùng được một lần.</p>}
      {error&&<div role="alert" className="error">{error}</div>}
      {notice&&<div role="status" className="notice">{notice}</div>}
      <UiButton variant="default" size="default" type="submit" className="btn primary" disabled={busy||seconds>0}>
        {busy?'Đang xử lý…':!resending?'Xác nhận':seconds?'Gửi lại sau '+seconds+' giây':'Gửi lại email'}
      </UiButton>
      {!resending&&<UiButton variant="link" size="default" type="button" className="link" disabled={busy} onClick={()=>{setError('');setResending(true)}}>Yêu cầu liên kết mới</UiButton>}
    </>}
    <UiButton variant={verified?'default':'link'} size="default" className={verified?'btn primary':'link'} type="button" onClick={onLogin}>Đăng nhập</UiButton>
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
    <div className="auth-heading">
      <img className="school-logo" src="/logo.jpg" width="46" height="46" alt=""/>
      <div><h1>{title}</h1>
        {forgot&&<p>Nhập email đã đăng ký để nhận liên kết đặt lại mật khẩu.</p>}
        {mode==='register'&&<p>Dùng email bạn có thể mở để xác thực tài khoản.</p>}
      </div>
    </div>
    {login&&returnTo.startsWith('problem/')&&<p className="auth-context">Sau khi đăng nhập, bạn sẽ quay lại bài <b>{returnTo.split(/[/?]/)[1]}</b> để viết mã và nộp bài.</p>}
    {!forgot&&<label className="field">Tên đăng nhập<UiInput autoFocus name="username" autoComplete="username" required maxLength={login?150:32}/></label>}
    {!login&&<label className="field">Email<UiInput autoFocus={forgot} name="email" type="email" autoComplete="email" required/></label>}
    {mode==='register'&&<Passwords/>}
    {login&&<><Secret name="password" label="Mật khẩu" current/>
      <UiButton variant="link" size="default" type="button" disabled={busy} className="link forgot" onClick={()=>enter('forgot-password')}>Quên mật khẩu?</UiButton></>}
    {err&&<div role="alert" className="error">{err}</div>}
    {notice&&<div role="status" className="notice">{notice}</div>}
    <UiButton variant="default" size="default" type="submit" disabled={busy} className="btn primary" aria-live="polite">
      {busy?<><i className="spinner"/>{login?'Đang đăng nhập…':forgot?'Đang gửi…':'Đang tạo tài khoản…'}</>:forgot?'Gửi liên kết khôi phục':title}
    </UiButton>
    {login&&<UiButton variant="link" size="default" type="button" disabled={busy} className="link" onClick={()=>enter('resend')}>Gửi lại email xác thực</UiButton>}
    <UiButton variant="link" size="default" type="button" disabled={busy} className="link" onClick={()=>enter(login?'register':'login')}>
      {login?'Chưa có tài khoản? Đăng ký':'Quay lại đăng nhập'}
    </UiButton>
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
    {ok&&<p role="status" className="notice success">{ok}</p>}
    {!user&&!reset&&<UiButton variant="default" size="default" className="btn primary" onClick={requireLogin}><LogIn size={16}/>Đăng nhập</UiButton>}
    {user&&!reset&&<form className="card stack" onSubmit={submit('account/profile')}>
      <h2 className="row"><Contact/> Hồ sơ của bạn</h2>
      <AvatarEditor user={user} refresh={refresh} showLabel/>
      <div className="muted">{user.username} · {user.email}</div>
      <label className="field">Tên hiển thị<UiInput name="name" defaultValue={user.name} maxLength={150}/></label>
      <label className="field">Giới thiệu<UiTextarea name="bio" defaultValue={user.bio} rows={3} maxLength={350}/></label>
      <UiButton variant="default" size="default" className="btn primary">Lưu hồ sơ</UiButton>
    </form>}
    {(user||reset)&&<form className="card stack" onSubmit={submit(reset?'password/reset':'account/password')}>
      <h2 className="row"><ShieldCheck/>Bảo mật</h2>
      {!reset&&<label className="field">Mật khẩu hiện tại<UiInput name="current_password" type="password" required autoComplete="current-password"/></label>}
      <Passwords/><UiButton variant="outline" size="default" className="btn">Đổi mật khẩu</UiButton>
    </form>}
    {err&&<p className="error" role="alert">{err}</p>}
  </div>
}
