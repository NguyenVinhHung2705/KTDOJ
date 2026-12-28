import {Button as UiButton} from '@/components/ui/button'
import type { ReactNode } from 'react'
import { AlertCircle, LogIn, RotateCw } from 'lucide-react'

type PendingProps = {
  label?: string
  error?: string
  retry?: () => void
  children?: ReactNode
}

export function Pending({label='Đang tải…', error, retry, children}: PendingProps) {
  if (error) return <div className="error feedback-error" role="alert">
    <AlertCircle size={18} aria-hidden="true"/>
    <span>{error}</span>
    {retry && <UiButton variant="outline" size="default" className="btn" onClick={retry}><RotateCw size={15}/>Thử lại</UiButton>}
    {children}
  </div>
  return <div className="pending" role="status">
    <span>{label}</span>
    <div aria-hidden="true"><i/><i/><i/></div>
  </div>
}

export function SignInPrompt({title, children, login}: {
  title: string
  children: ReactNode
  login: () => void
}) {
  return <section className="card stack access-prompt">
    <h1>{title}</h1>
    <p>{children}</p>
    <div className="row">
      <UiButton variant="default" size="default" className="btn primary" onClick={login}><LogIn size={17}/>Đăng nhập để tiếp tục</UiButton>
      <a href="#/problems" className="btn">Kho bài tập</a>
    </div>
  </section>
}
