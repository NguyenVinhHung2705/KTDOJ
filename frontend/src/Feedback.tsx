import {Button as UiButton} from '@/components/ui/button'
import { Alert } from '@/components/ui/alert'
import { Skeleton } from '@/components/ui/skeleton'
import type { ReactNode } from 'react'
import { AlertCircle, LogIn, RotateCw } from 'lucide-react'

type PendingProps = {
  label?: string
  error?: string
  retry?: () => void
  children?: ReactNode
}

export function Pending({label='Đang tải…', error, retry, children}: PendingProps) {
  if (error) return <Alert variant="destructive" className="error feedback-error">
    <AlertCircle size={18} aria-hidden="true"/>
    <span>{error}</span>
    {retry && <UiButton variant="outline" size="default" className="btn" onClick={retry}><RotateCw size={15}/>Thử lại</UiButton>}
    {children}
  </Alert>
  return <div className="pending" role="status">
    <span>{label}</span>
    <div aria-hidden="true"><Skeleton/><Skeleton/><Skeleton/></div>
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
      <UiButton asChild variant="outline"><a href="#/problems" className="btn">Kho bài tập</a></UiButton>
    </div>
  </section>
}
