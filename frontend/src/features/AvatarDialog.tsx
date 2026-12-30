import { Slider } from '@/components/ui/slider'
import {Input as UiInput} from '@/components/ui/input'
import {Modal} from '@/components/Modal'
import {Button as UiButton} from '@/components/ui/button'
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react'
import { ImagePlus, RotateCcw, X, ZoomIn } from 'lucide-react'
import { api, type User } from '../api/client'
import { Avatar } from './Avatar'
import './AvatarDialog.css'

const outputSize = 256
type Crop = { image: HTMLImageElement; x: number; y: number; side: number }

function centered(image: HTMLImageElement, zoom = 1, x = image.naturalWidth / 2, y = image.naturalHeight / 2): Crop {
  const { naturalWidth: w, naturalHeight: h } = image
  const side = Math.min(w, h) / zoom
  const clamp = (center: number, limit: number) => Math.min(limit - side, Math.max(0, center - side / 2))
  return { image, x: clamp(x, w), y: clamp(y, h), side }
}

async function readImage(file: File) {
  if (file.size > 10 * 1024 * 1024) throw new Error('Ảnh quá lớn. Hãy chọn ảnh tối đa 10 MB.')
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
    throw new Error('Hãy chọn tệp JPG, PNG hoặc WebP.')
  }
  const image = new Image()
  const url = URL.createObjectURL(file)
  try {
    image.src = url
    await image.decode()
  } catch {
    throw new Error('Không đọc được ảnh. Hãy chọn tệp khác.')
  } finally {
    URL.revokeObjectURL(url)
  }
  if (image.naturalWidth * image.naturalHeight > 40_000_000) {
    throw new Error('Độ phân giải quá lớn. Hãy chọn ảnh tối đa 40 megapixel.')
  }
  return centered(image)
}

// Use the exact preview pixels for the upload. Only the server applies lossy compression.
async function uploadData(canvas: HTMLCanvasElement, user: number) {
  const blob = await new Promise<Blob | null>(resolve => canvas.toBlob(resolve, 'image/png'))
  if (!blob) throw new Error('Không tạo được ảnh. Hãy chọn lại ảnh.')
  const data = new FormData()
  data.append('user', String(user))
  data.append('image', blob, 'avatar.png')
  return data
}

type Props = { user: User; close: () => void; refresh: () => void }

export default function AvatarDialog({ user, close, refresh }: Props) {
  const file = useRef<HTMLInputElement>(null)
  const canvas = useRef<HTMLCanvasElement>(null)
  const drag = useRef<{ id: number; x: number; y: number } | null>(null)
  const [crop, setCrop] = useState<Crop>()
  const [remove, setRemove] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const zoom = crop ? Math.min(crop.image.naturalWidth, crop.image.naturalHeight) / crop.side : 1


  useEffect(() => {
    if (!crop) return
    const ctx = canvas.current!.getContext('2d')!
    ctx.imageSmoothingQuality = 'high'
    ctx.clearRect(0, 0, outputSize, outputSize)
    ctx.drawImage(crop.image, crop.x, crop.y, crop.side, crop.side, 0, 0, outputSize, outputSize)
  }, [crop])

  function pan(dx: number, dy: number) {
    if (!crop || busy) return
    const scale = crop.side / canvas.current!.clientWidth
    setCrop(centered(crop.image, zoom, crop.x + crop.side / 2 - dx * scale, crop.y + crop.side / 2 - dy * scale))
  }

  function move(e: PointerEvent<HTMLCanvasElement>) {
    if (drag.current?.id !== e.pointerId) return
    pan(e.clientX - drag.current.x, e.clientY - drag.current.y)
    drag.current = { id: e.pointerId, x: e.clientX, y: e.clientY }
  }

  function nudge(e: KeyboardEvent<HTMLCanvasElement>) {
    const delta: Record<string, number[]> = { ArrowLeft: [-5, 0], ArrowRight: [5, 0], ArrowUp: [0, -5], ArrowDown: [0, 5] }
    if (!delta[e.key]) return
    e.preventDefault()
    pan(delta[e.key][0], delta[e.key][1])
  }

  async function choose(image: File) {
    setBusy(true)
    setError('')
    setCrop(undefined)
    try {
      setCrop(await readImage(image))
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  async function save() {
    setBusy(true)
    setError('')
    try {
      const data = remove ? { user: user.id, remove: true } : await uploadData(canvas.current!, user.id)
      await api('account/avatar', data, AbortSignal.timeout(30000))
      refresh()
      close()
    } catch (e) {
      setError(e instanceof TypeError || (e as Error).name === 'TimeoutError'
        ? 'Chưa kết nối được máy chủ. Hãy thử lại.' : (e as Error).message)
      setBusy(false)
    }
  }

  return <Modal className="avatar-dialog" title={remove?'Khôi phục ảnh mặc định?':'Đổi ảnh đại diện'} close={close} busy={busy}>
    <header>
      <h2 id="avatar-title">{remove ? 'Khôi phục ảnh mặc định?' : 'Đổi ảnh đại diện'}</h2>
      <UiButton variant="ghost" size="icon-sm" type="button" disabled={busy} aria-label="Đóng" onClick={close}><X size={19}/></UiButton>
    </header>
    {crop ? <>
      <div className="avatar-crop">
        <canvas width={outputSize} height={outputSize} ref={canvas} tabIndex={0}
          aria-label="Vùng cắt ảnh" aria-describedby="avatar-hint" onKeyDown={nudge}
          onPointerDown={e => {
            if (!e.isPrimary || e.button !== 0) return
            e.currentTarget.setPointerCapture(e.pointerId)
            drag.current = { id: e.pointerId, x: e.clientX, y: e.clientY }
          }}
          onPointerMove={move} onLostPointerCapture={() => { drag.current = null }}/>
      </div>
      <p id="avatar-hint">Kéo ảnh hoặc dùng phím mũi tên để căn chỉnh.</p>
      <label className="avatar-zoom">
        <ZoomIn size={17}/>
        <Slider aria-label="Thu phóng" min={1} max={4} step={0.01} value={[zoom]} disabled={busy}
          aria-valuetext={Math.round(zoom*100)+'%'}
          onValueChange={([scale])=>setCrop(centered(crop.image,scale,crop.x+crop.side/2,crop.y+crop.side/2))}/>
        <span>{Math.round(zoom * 100)}%</span>
      </label>
    </> : <>
      <Avatar name={user.username} url={remove ? null : user.avatar_url}/>
      <p>{remove ? 'Ảnh hiện tại sẽ bị xóa khỏi hồ sơ của bạn.' : 'JPG, PNG hoặc WebP · Tối đa 10 MB'}</p>
    </>}
    {error && <div role="alert">{error}</div>}
    {!remove && <UiInput type="file" aria-label="Tệp ảnh đại diện" hidden ref={file} accept="image/jpeg,image/png,image/webp"
      onChange={e => {
        const image = e.target.files?.[0]
        e.target.value = ''
        if (image) void choose(image)
      }}/>}
    <div className="avatar-buttons">
      {remove ? <UiButton variant="outline" size="default" type="button" onClick={close} disabled={busy}>Hủy</UiButton>
        : <UiButton variant={crop?'outline':'default'} size="default" type="button" className={crop ? '' : 'avatar-primary'} onClick={() => file.current?.click()} disabled={busy}>
          <ImagePlus size={17}/>{crop ? 'Chọn lại' : 'Chọn ảnh'}</UiButton>}
      {(remove || crop) && <UiButton variant="default" size="default" type="button" disabled={busy} className="avatar-primary" onClick={save}>
        {busy ? 'Đang lưu…' : remove ? 'Khôi phục' : 'Lưu ảnh'}
      </UiButton>}
    </div>
    {user.avatar_url && !remove && !crop && <UiButton variant="link" size="fit" type="button" className="avatar-reset" disabled={busy}
      onClick={() => { setRemove(true); setError('') }}>
      <RotateCcw size={15}/>Dùng ảnh mặc định
    </UiButton>}
  </Modal>
}
