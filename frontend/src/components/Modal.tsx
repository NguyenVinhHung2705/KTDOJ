import { useState, type ReactNode } from 'react'
import { Dialog, DialogContent, DialogTitle } from './ui/dialog'

type Props={title:string;className:string;children:ReactNode;close:()=>void;busy?:boolean;editor?:boolean}

export function Modal({title,className,children,close,busy,editor}:Props){
  const [opener]=useState(()=>document.activeElement)
  return <Dialog open onOpenChange={open=>{if(!open&&!busy)close()}}>
    <DialogContent className={'kt-modal tw:block tw:p-0 tw:max-w-none tw:sm:max-w-none '+className}
      showCloseButton={false} aria-describedby={undefined}
      onInteractOutside={event=>event.preventDefault()}
      onOpenAutoFocus={event=>{
        const input=editor&&document.querySelector<HTMLInputElement>('.sd-snippets input')
        if(input){event.preventDefault();input.focus()}
      }}
      onCloseAutoFocus={event=>{
        const editorArea=editor&&document.querySelector<HTMLElement>('.editor .cm-content')
        const target=editorArea||opener
        if(target instanceof HTMLElement&&target.isConnected){event.preventDefault();target.focus({preventScroll:true})}
      }}>
      <DialogTitle className="tw:sr-only">{title}</DialogTitle>
      {children}
    </DialogContent>
  </Dialog>
}
