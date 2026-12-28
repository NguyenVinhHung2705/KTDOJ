import { useEffect, useState } from 'react'

export type User = {
  id: number
  username: string
  name: string
  email: string
  bio: string
  avatar_url: string | null
  staff: boolean
  admin: boolean
  permissions: string[]
}
export type PageProps = { user: User | null; parts: string[]; requireLogin: () => void; refresh: () => void }

export class FormError extends Error {
  fields:Record<string,string[]>
  constructor(message:string, fields:Record<string,string[]>){
    super(message)
    this.fields=fields
  }
}

export async function api<T = any>(path: string, data?: unknown, signal?: AbortSignal, method: 'POST' | 'PATCH' = 'POST'): Promise<T> {
  const [base, query] = path.split('?')
  const token = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] || ''
  const response = await fetch('/api/' + base.replace(/^\/+|\/+$/g, '') + '/' + (query ? '?' + query : ''), {
    method: data === undefined ? 'GET' : method,
    headers: data === undefined ? {} : { ...(data instanceof FormData ? {} : { 'Content-Type': 'application/json' }), 'X-CSRFToken': token },
    body: data === undefined ? undefined : data instanceof FormData ? data : JSON.stringify(data),
    cache: 'no-store', signal,
  })
  const result = await response.json().catch(() => ({}))
  if (!response.ok) {
    if (base !== 'session' && response.status === 403) {
      window.dispatchEvent(new Event('ktdoj:verify-session'))
    }
    if (response.status === 403 && result.detail?.includes('CSRF')) {
      throw new Error('Phiên làm việc đã thay đổi. Hãy tải lại trang.')
    }
    if(result.errors)throw new FormError(result.detail,result.errors)
    throw new Error(result.detail || (response.status === 404 ? 'Không tìm thấy dữ liệu.' : 'Yêu cầu chưa thực hiện được.'))
  }
  return result
}

export function useApi<T = any>(path: string | null, interval = 0) {
  const [state, set] = useState<{ key?: string; data?: T; error?: string }>({})
  const [nonce, bump] = useState(0)
  useEffect(() => {
    if (!path) { set({}); return }
    let live = true
    let timer: number
    async function load() {
      try {
        const data = await api<T>(path!)
        if (live) set({ key: path!, data })
      } catch (e) {
        if (live) set({ key: path!, error: (e as Error).message })
      } finally {
        if (live && interval) timer = window.setTimeout(load, interval)
      }
    }
    load()
    return () => { live = false; clearTimeout(timer) }
  }, [path, interval, nonce])
  return { ...(path && state.key === path ? state : {}), reload: () => bump(n => n + 1) }
}

export function go(path: string) {
  window.location.hash = '#/' + path.replace(/^\//, '')
}
export function dateTime(value: string) {
  return new Date(value).toLocaleString('vi-VN', { dateStyle: 'short', timeStyle: 'short' })
}
