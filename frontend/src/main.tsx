import { createRoot } from 'react-dom/client'
import { SystemStatus } from './features/SystemStatus'
import './styles.css'

createRoot(document.getElementById('root')!).render(
  <main>
    <header><span aria-hidden="true">&gt;_</span> KTDOJ</header>
    <section>
      <p className="label">Bản phát triển</p>
      <h1>Hệ thống luyện tập<br />thuật toán<span>.</span></h1>
      <div className="bars" aria-hidden="true">
        {[2, 5, 3, 7, 4, 8, 1, 6, 9].map(height =>
          <i key={height} style={{ height: height * 10 + '%' }} />
        )}
      </div>
    </section>
    <SystemStatus />
  </main>,
)
