import { useEffect, useState } from 'react'
import { api } from '../api/client'

type Props={path:string; userId?:number; entry?:number; ended:boolean}

export default function ProblemPresence({path,userId,entry,ended}:Props){
  const [count,setCount]=useState<number|null>(null)
  useEffect(()=>{
    if(ended)return
    let timer:number|undefined
    let request:AbortController|undefined
    const url=path+'/presence'+(entry?'?entry='+entry:'')
    function stop(){
      clearTimeout(timer)
      request?.abort()
      request=undefined
    }
    async function refresh(){
      stop()
      if(document.hidden)return
      const current=new AbortController()
      request=current
      const timeout=window.setTimeout(()=>current.abort(),6500)
      try{
        const data=await api<{count:number}>(url,userId?{user:userId}:undefined,current.signal)
        if(request===current)setCount(Number.isSafeInteger(data.count)&&data.count>=0?data.count:null)
      }catch{
        if(request===current)setCount(null)
      }finally{
        clearTimeout(timeout)
        if(request===current)timer=window.setTimeout(refresh,8000)
      }
    }
    void refresh()
    document.addEventListener('visibilitychange',refresh)
    return ()=>{stop();document.removeEventListener('visibilitychange',refresh)}
  },[path,userId,entry,ended])
  if(ended)return null
  return <span className={'sd-presence'+(count===null?' offline':'')}
    title={count===null?'Chưa nhận được số liệu trực tuyến':'Tài khoản đang mở bài trong '+(entry?'phiên thi này':'chế độ luyện tập')+' · cập nhật mỗi 8 giây'}>
    <i aria-hidden="true"/>{count===null?'—':count.toLocaleString('vi-VN')} đang làm
  </span>
}
