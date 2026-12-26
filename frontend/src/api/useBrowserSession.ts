import {useCallback, useEffect, useRef, useState} from 'react'
import {api, type User} from './client'

// UI hint and cross-tab notification only. Authentication stays in the HttpOnly cookie.
const presenceKey = 'ktdoj:presence'
let fallbackOwner:string|null=null
function previousOwner(){
  try {return localStorage.getItem(presenceKey)} catch {return fallbackOwner}
}
function announce(value:string|null){
  fallbackOwner=value
  try {
    if(value===null)localStorage.removeItem(presenceKey)
    else localStorage.setItem(presenceKey,value)
  }catch{ /* Each page still verifies its own session. */ }
}

export function useBrowserSession(){
  const [user,setUser]=useState<User|null>(null)
  const [ready,setReady]=useState(false)
  const [err,setErr]=useState('')
  const [expired,setExpired]=useState(false)
  const generation=useRef(0)
  const owner=user?.id

  const refresh=useCallback(async()=>{
    const ticket=++generation.current
    try{
      const result=await api<{user:User|null}>('session',undefined,AbortSignal.timeout?.(12000))
      if(ticket!==generation.current)return
      const before=previousOwner()
      if(result.user){
        announce(String(result.user.id))
        setExpired(false)
      }else if(before){
        setExpired(true)
        announce(null)
      }
      setUser(result.user)
      setErr('')
    }catch{
      if(ticket===generation.current)setErr('Chưa kết nối được máy chủ.')
    }finally{
      if(ticket===generation.current)setReady(true)
    }
  },[])

  const signout=useCallback(async()=>{
    try{
      await api('logout',{})
      ++generation.current
      announce(null)
      setUser(null)
      setExpired(false)
      setErr('')
      return true
    }catch(e){
      setErr((e as Error).message)
      return false
    }
  },[])

  useEffect(()=>{
    void refresh()
    const changed=(e:StorageEvent)=>{
      if(e.key===presenceKey)void refresh()
    }
    const restored=(e:PageTransitionEvent)=>{if(e.persisted)void refresh()}
    window.addEventListener('storage',changed)
    window.addEventListener('pageshow',restored)
    window.addEventListener('focus',refresh)
    window.addEventListener('online',refresh)
    window.addEventListener('ktdoj:verify-session',refresh)
    return ()=>{
      ++generation.current
      window.removeEventListener('storage',changed)
      window.removeEventListener('pageshow',restored)
      window.removeEventListener('focus',refresh)
      window.removeEventListener('online',refresh)
      window.removeEventListener('ktdoj:verify-session',refresh)
    }
  },[refresh])

  useEffect(()=>{
    if(!owner)return
    let active=true
    let timer:number
    async function pulse(leaving=false){
      const token=document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/)?.[1]
      if(!token){
        if(active&&!leaving)void refresh()
        return
      }
      try{
        const response=await fetch('/api/session/presence/',{
          method:'POST',keepalive:leaving,credentials:'same-origin',cache:'no-store',
          headers:{'X-CSRFToken':token,'Content-Type':'application/json'},
          body:JSON.stringify({user:owner}),
          signal:leaving?undefined:AbortSignal.timeout?.(12000)
        })
        if(!active||leaving)return
        if([401,403,409].includes(response.status))void refresh()
        else if(!response.ok)setErr('Không thể xác nhận phiên đăng nhập.')
        else setErr('')
      }catch{
        if(active&&!leaving)setErr('Mất kết nối. Phiên có thể hết hạn nếu không kết nối lại trong 5 phút.')
      }
    }
    function start(){
      active=true
      window.clearInterval(timer)
      void pulse()
      timer=window.setInterval(()=>void pulse(),30000)
    }
    function leave(){
      active=false
      window.clearInterval(timer)
      // All tabs share a lease. The last one to leave starts the final 300 seconds.
      void pulse(true)
    }
    const show=(e:PageTransitionEvent)=>{if(e.persisted)start()}
    const reconnect=()=>{if(active)void pulse()}
    start()
    window.addEventListener('pagehide',leave)
    window.addEventListener('pageshow',show)
    window.addEventListener('online',reconnect)
    window.addEventListener('focus',reconnect)
    return ()=>{
      active=false
      window.clearInterval(timer)
      window.removeEventListener('pagehide',leave)
      window.removeEventListener('pageshow',show)
      window.removeEventListener('online',reconnect)
      window.removeEventListener('focus',reconnect)
    }
  },[owner,refresh])
  return {user,ready,refresh,signout,err,expired,dismiss:()=>setExpired(false)}
}
