import {Button as UiButton} from '@/components/ui/button'
import { lazy, Suspense, useId, useState } from 'react'
import { Camera } from 'lucide-react'
import type { User } from '../api/client'
import './Avatar.css'

const AvatarDialog = lazy(() => import('./AvatarDialog'))

function Robot({name}:{name:string}){
  const id=useId()
  const hue=Array.from(name).reduce((h,c)=>(h*31+c.charCodeAt(0))%360,202)
  return <svg viewBox="0 0 96 96" aria-hidden="true" style={{filter:'hue-rotate('+hue+'deg)'}}>
    <defs>
      <linearGradient id={id+"-bg"} x2=".9" y2="1"><stop stopColor="#d5f5ff"/><stop offset="1" stopColor="#6696e6"/></linearGradient>
      <linearGradient id={id+"-bot"} x2=".2" y2="1"><stop stopColor="#fff"/><stop offset="1" stopColor="#adc7ed"/></linearGradient>
    </defs>
    <rect width="96" height="96" fill={'url(#'+id+'-bg)'}/>
    <path d="M0 72L80 0h16L0 88M56 96l40-37v37" fill="#ffffff26"/>
    <path d="M16 100Q18 71 48 71T80 100" fill="#203564"/>
    <path d="M25 98L31 82Q48 90 65 82L71 98" fill={'url(#'+id+'-bot)'}/>
    <g transform="rotate(-7 48 52)">
      <path d="M49 28V14" stroke="#344876" strokeWidth="4"/>
      <circle cx="49" cy="13" r="5" fill="#3257b2"/><circle cx="48" cy="12" r="2" fill="#c3fbff"/>
      <rect x="9" y="42" width="78" height="20" rx="7" fill="#354e85"/>
      <rect x="15" y="24" width="66" height="54" rx="22" fill={'url(#'+id+'-bot)'} stroke="#6083be" strokeWidth="1.5"/>
      <rect x="21" y="34" width="54" height="33" rx="15" fill="#152848"/>
      <path d="M34 46v7m28-7v7" stroke="#66edff" strokeWidth="5" strokeLinecap="round"/>
      <path d="M44 55q4 5 8 0" stroke="#d3faff" strokeWidth="2.5" strokeLinecap="round" fill="none"/>
      <path d="M24 36q4-8 15-8" stroke="white" strokeWidth="3" strokeLinecap="round" fill="none"/>
    </g>
  </svg>
}

type PhotoProps = { name: string; url: string | null; compact?: boolean }

export function Avatar({ name, url, compact }: PhotoProps) {
  const [failed, setFailed] = useState<string>()
  return <span className={compact ? 'avatar' : 'pf-avatar'}>
    {url && url !== failed
      ? <img src={url} alt="" width="256" height="256" onError={() => setFailed(url)}/>
      : compact ? name[0].toUpperCase() : <Robot name={name}/>}
  </span>
}

type EditorProps = { user: User; refresh: () => void; showLabel?: boolean }

export function AvatarEditor({ user, refresh, showLabel }: EditorProps) {
  const [open, setOpen] = useState(false)
  return <>
    <UiButton variant="embedded" size="embedded" type="button" className="avatar-edit" title="Đổi ảnh đại diện" aria-label="Đổi ảnh đại diện"
      aria-haspopup="dialog" onClick={() => setOpen(true)}>
      <span className="avatar-trigger">
        <Avatar name={user.username} url={user.avatar_url}/>
        <span className="avatar-camera"><Camera size={15} aria-hidden="true"/></span>
      </span>
      {showLabel && <span>Đổi ảnh đại diện</span>}
    </UiButton>
    {open && <Suspense fallback={<span role="status">Đang mở…</span>}>
      <AvatarDialog user={user} refresh={refresh} close={() => setOpen(false)}/>
    </Suspense>}
  </>
}
