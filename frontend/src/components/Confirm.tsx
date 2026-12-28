import { useEffect, useState, useRef } from 'react'
import { AlertDialog, AlertDialogContent, AlertDialogTitle, AlertDialogDescription, AlertDialogFooter, AlertDialogAction, AlertDialogCancel } from './ui/alert-dialog'

type Request={message:string;resolve:(yes:boolean)=>void}
let show:((request:Request)=>void)|undefined
export function ask(message:string){
  return new Promise<boolean>(resolve=>show?show({message,resolve}):resolve(false))
}

export function ConfirmHost(){
  const opener=useRef<Element|null>(null)
  const [request,setRequest]=useState<Request>()
  useEffect(()=>{
    let current:Request|undefined
    show=next=>{
      current?.resolve(false)
      opener.current=document.activeElement
      current=next
      setRequest(next)
    }
    const cancel=()=>{current?.resolve(false);current=undefined;setRequest(undefined)}
    window.addEventListener('hashchange',cancel)
    return ()=>{window.removeEventListener('hashchange',cancel);show=undefined;current?.resolve(false)}
  },[])
  function finish(yes:boolean){request?.resolve(yes);setRequest(undefined)}
  return <AlertDialog open={!!request} onOpenChange={open=>{if(!open)finish(false)}}>
    <AlertDialogContent onCloseAutoFocus={e=>{
      if(opener.current instanceof HTMLElement&&opener.current.isConnected){e.preventDefault();opener.current.focus({preventScroll:true})}
    }}>
      <AlertDialogTitle>Xác nhận thao tác</AlertDialogTitle>
      <AlertDialogDescription>{request?.message}</AlertDialogDescription>
      <AlertDialogFooter>
        <AlertDialogCancel>Hủy</AlertDialogCancel>
        <AlertDialogAction onClick={()=>finish(true)}>Xác nhận</AlertDialogAction>
      </AlertDialogFooter>
    </AlertDialogContent>
  </AlertDialog>
}
