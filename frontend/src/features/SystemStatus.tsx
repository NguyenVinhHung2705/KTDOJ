import { useEffect, useState } from 'react'
import { checkHealth } from '../api/health'

const messages = {
  checking: 'Đang kiểm tra kết nối…',
  ready: 'API và PostgreSQL đã kết nối',
  offline: 'Không kết nối được API hoặc PostgreSQL',
}

export function SystemStatus() {
  const [status, setStatus] = useState<keyof typeof messages>('checking')

  useEffect(() => {
    if (status === 'checking') {
      checkHealth().then(ok => setStatus(ok ? 'ready' : 'offline'))
    }
  }, [status])

  return (
    <footer>
      <p role="status" className={status}>{messages[status]}</p>
      <button disabled={status === 'checking'} onClick={() => setStatus('checking')}>
        Kiểm tra lại
      </button>
    </footer>
  )
}
