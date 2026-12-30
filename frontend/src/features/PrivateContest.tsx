import { Checkbox } from '@/components/ui/checkbox'
import {Modal} from '@/components/Modal'
import {Input as UiInput} from '@/components/ui/input'
import {Button as UiButton} from '@/components/ui/button'
import {NativeSelect as UiNativeSelect} from '@/components/ui/native-select'
import {Textarea as UiTextarea} from '@/components/ui/textarea'
import {ask} from '@/components/Confirm'
import { Pending } from '../Feedback'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { ArrowDown, ArrowUp, Check, Copy, ExternalLink, GripVertical, LockKeyhole, Plus, RefreshCw, X } from 'lucide-react'
import { api, go, useApi, type PageProps } from '../api/client'
import { Level, normal as normalize, scoringLabels, topicOptions, type CatalogItem } from './Catalog'
import './PrivateContest.css'

type Problem = Pick<CatalogItem,'code'|'title'|'difficulty'|'topic'|'status'|'points'|'scoring'> & {id:number}
type Config = {
  id?:number; published:boolean; title:string; rules:string; format:string; duration:number
  start:string|null; freeze_minutes:number; problem_ids:number[]; participate:boolean
}
type Room = {
  id:number; title:string; format:string; start:string; end:string; owner:boolean; count:number
}
type Invite = Room & { rules:string; joined:boolean; host:string }
type Listing = Room & { joined:number; status:keyof typeof states }
export type Controls = { url:string; members:{id:number; name:string}[] }
const states = { draft:'Bản nháp', upcoming:'Sắp diễn ra', live:'Đang diễn ra', ended:'Đã kết thúc', cancelled:'Đã hủy' }
const initial:Config = { published:false, title:'', rules:'', format:'ICPC', duration:120, start:null,
  freeze_minutes:0, problem_ids:[], participate:false }
export const timeVN = (value:string) => new Date(value).toLocaleString('vi-VN',
  { timeZone:'Asia/Ho_Chi_Minh', dateStyle:'short', timeStyle:'short' })
const inputTime = (ms:number) => new Date(ms + 7*3600000).toISOString().slice(0,16)
const back = <UiButton asChild variant="outline"><a className="btn" href="#/contests">Lịch thi</a></UiButton>

export function RoomControls({id,controls,upcoming,ownEntry,reload}:{
  id:number; controls:Controls; upcoming:boolean; ownEntry?:number; reload:()=>void
}) {
  const [busy,lock] = useState(false), [message,write] = useState(''), [error,warn] = useState('')
  const [notice,notify] = useState('')
  const link=useRef<HTMLInputElement>(null)
  const local=controls.url && ['localhost','127.0.0.1','[::1]'].includes(new URL(controls.url).hostname)
  async function copy(){
    try {
      await navigator.clipboard.writeText(controls.url)
      notify('Đã sao chép liên kết mời.')
    } catch {
      link.current?.select()
      notify('Hãy sao chép liên kết đã chọn.')
    }
  }
  async function act(action:string,body:object,success:string,confirmText?:string){
    if (busy || (confirmText && !await ask(confirmText)))return
    lock(true);warn('');notify('')
    try {
      await api('contests/'+id+'/'+action,body)
      if (action==='announce')write('')
      reload();notify(success)
    } catch(e){warn((e as Error).message)} finally {lock(false)}
  }
  return <section className="card stack">
    <div className="row between">
      <h2 className="row"><LockKeyhole/>Quản lý phòng</h2>
      {upcoming && <UiButton asChild variant="outline"><a className="btn" href={'#/contests/'+id+'/edit'}>Chỉnh sửa cuộc thi</a></UiButton>}
    </div>
    {controls.url && <>
      <div className="row ct-inline">
        <UiInput ref={link} aria-label="Liên kết mời" readOnly value={controls.url} onFocus={e=>e.target.select()}/>
        <UiButton variant="default" size="default" className="btn primary" disabled={busy} onClick={copy}><Copy/>Sao chép liên kết</UiButton>
        <UiButton variant="outline" size="default" className="btn" disabled={busy} onClick={()=>act('invite/rotate',{},'Đã tạo liên kết mới.',
          'Liên kết cũ sẽ hết hiệu lực. Thành viên hiện tại vẫn được tham gia. Tạo lại liên kết?')}><RefreshCw/>Tạo lại</UiButton>
      </div>
      {local && <small>Liên kết này chỉ mở được trên máy đang chạy KTDOJ. Để mời từ máy khác, hãy cấu hình địa chỉ truy cập chung cho website.</small>}
    </>}
    {error && <div className="error" role="alert">{error}</div>}
    {notice && <div role="status" className="notice">{notice}</div>}
    <details className="ct-rules">
      <summary>Danh sách thí sinh ({controls.members.length})</summary>
      {controls.members.length===0 && <p>Chưa có thí sinh.</p>}
      {controls.members.map(m=><div className="ct-line pc-member" key={m.id}>
        <b>{m.name}{m.id===ownEntry?' (Bạn)':''}</b>
        {upcoming && m.id!==ownEntry && <UiButton variant="outline" size="default" className="btn danger" disabled={busy}
          onClick={()=>act('remove',{entry:m.id},'Đã loại thí sinh.', 'Loại '+m.name+' và chặn tham gia lại phòng này?')}>Loại</UiButton>}
      </div>)}
    </details>
    {controls.url && <div className="row ct-inline">
      <UiInput aria-label="Thông báo mới" disabled={busy} placeholder="Viết thông báo cho thí sinh" value={message}
        maxLength={2000} onChange={e=>write(e.target.value)}/>
      <UiButton variant="outline" size="default" disabled={busy||!message.trim()} className="btn" onClick={()=>act('announce',{text:message},'Đã đăng thông báo.')}>Đăng thông báo</UiButton>
      <UiButton variant="outline" size="default" className="btn danger" disabled={busy} onClick={()=>act('cancel',{},'Đã hủy cuộc thi.',
        'Hủy cuộc thi? Mọi người sẽ không thể nộp bài hoặc tham gia nữa.')}>Hủy cuộc thi</UiButton>
    </div>}
  </section>
}

export function PrivatePage({ user, parts, requireLogin }:PageProps) {
  if (!user) return <div className="card stack">
    <h1>{parts[0]==='invite'?'Lời mời tham gia cuộc thi':'Cuộc thi riêng tư'}</h1>
    <p>Đăng nhập để tiếp tục. Bạn sẽ quay lại đây sau khi đăng nhập.</p>
    <div className="row"><UiButton variant="default" size="default" className="btn primary" onClick={requireLogin}>Đăng nhập</UiButton>{back}</div>
  </div>
  if (parts[0] === 'invite') return <Invitation token={parts[1] || ''}/>
  if (parts[1] === 'mine') return <MyRooms/>
  return <EditorPage id={parts[1]==='new' ? undefined : parts[1]}/>
}

function MyRooms() {
  const { data, error, reload } = useApi<{items:Listing[]}>('contests/mine', 15000)
  return <>
    <div className="page-head"><h1>Cuộc thi của tôi</h1><div className="row">{back}
      <UiButton asChild variant="default"><a className="btn primary" href="#/contests/new"><Plus/>Tạo cuộc thi</a></UiButton></div></div>
    {(error||!data)&&<Pending error={error} retry={reload} label="Đang tải cuộc thi…"/>}
    {data && !data.items.length && <div className="card empty">Bạn chưa tạo hoặc tham gia cuộc thi riêng tư nào.</div>}
    {data?.items.map(r => <article className="card row between" key={r.id}>
      <div className="ct-summary">
        <div className="row ct-tags"><span className={'ct-status ct-'+r.status}>{states[r.status]}</span>
          <span>{r.owner?'Chủ phòng':'Thí sinh'}</span><span>{r.format} · {r.count} bài</span></div>
        <h2>{r.title}</h2>
        {r.status!=='draft' && <small>{timeVN(r.start)} – {timeVN(r.end)} (GMT+7) · {r.joined} thí sinh</small>}
      </div>
      <UiButton asChild variant="outline"><a className="btn" href={'#/contests/'+r.id+(r.status==='draft'?'/edit':'')}>
        {r.status==='draft'?'Tiếp tục soạn':'Mở phòng'}</a></UiButton>
    </article>)}
  </>
}

function Invitation({token}:{token:string}) {
  const [room,setRoom] = useState<Invite>()
  const [error,warn] = useState('')
  const [busy,setBusy] = useState(false)
  useEffect(()=>{
    const controller = new AbortController()
    api<Invite>('contests/invite/preview',{token},controller.signal).then(setRoom)
      .catch(e=>{if(!controller.signal.aborted)warn(e.message)})
    return ()=>controller.abort()
  },[token])
  async function join(){
    setBusy(true)
    try {
      const result = await api<{id:number}>('contests/invite/join',{token})
      go('contests/'+result.id)
    } catch(e){warn((e as Error).message);setBusy(false)}
  }
  return <section className="card stack ct-featured pc-invite">
    <div className="row"><LockKeyhole/>Lời mời thi riêng tư</div>
    {error && <div className="error" role="alert">{error}</div>}
    {!room && !error && <p role="status">Đang kiểm tra lời mời…</p>}
    {room && <>
      <h1>{room.title}</h1>
      <div className="row ct-tags"><b>{room.host}</b> · {room.format} · {room.count} bài · Không Rating</div>
      <p className="ct-text">{room.rules}</p>
      <p>{timeVN(room.start)} – {timeVN(room.end)} (GMT+7)</p>
      <p className="muted">Tất cả thí sinh kết thúc cùng giờ. Nếu vào muộn, bạn chỉ còn thời gian thi còn lại.</p>
    </>}
    <div className="row">{room && (room.joined || room.owner
      ? <UiButton asChild variant="default"><a className="btn primary" href={'#/contests/'+room.id}>Vào phòng</a></UiButton>
      : <UiButton variant="default" size="default" className="btn primary" disabled={busy} onClick={join}>Tham gia</UiButton>)}{back}</div>
  </section>
}

function ProblemPicker({ items, selected, close, apply }:{
  items:Problem[]; selected:number[]; close:()=>void; apply:(ids:number[])=>void
}) {
  const [ids,select] = useState(selected)
  const [q,search] = useState(''), [level,setLevel] = useState(''), [topic,setTopic] = useState('')
  const [status,setStatus] = useState('')
  const query = normalize(q.trim())
  const visible = items.filter(p=>(!level||p.difficulty===level)&&(!topic||p.topic===topic)
    &&(!status||(p.status||'new')===status)&&normalize(p.code+' '+p.title+' '+p.topic).includes(query))
  return <Modal className="pc-picker" title="Chọn bài từ kho đề" close={close}>
    <div className="stack">
      <div className="row between"><h2>Chọn bài từ kho đề</h2>
        <UiButton variant="ghost" size="icon" className="icon" aria-label="Đóng" onClick={close}><X/></UiButton></div>
      <div className="ct-filters">
        <UiInput type="search" placeholder="Tên, mã bài hoặc chủ đề" aria-label="Tên hoặc mã bài" value={q} onChange={e=>search(e.target.value)}/>
        <UiNativeSelect inline aria-label="Chủ đề" value={topic} onChange={e=>setTopic(e.target.value)}>
          <option value="">Mọi chủ đề</option>{topicOptions(items)}
        </UiNativeSelect>
        <UiNativeSelect inline aria-label="Độ khó" value={level} onChange={e=>setLevel(e.target.value)}>
          <option value="">Mọi độ khó</option>{['Dễ','Trung bình','Khó'].map(l=><option key={l}>{l}</option>)}
        </UiNativeSelect>
        <UiNativeSelect inline aria-label="Trạng thái giải" value={status} onChange={e=>setStatus(e.target.value)}>
          <option value="">Mọi trạng thái</option><option value="solved">Đã giải</option>
          <option value="tried">Đã thử</option><option value="new">Chưa thử</option>
        </UiNativeSelect>
      </div>
      <div className="pc-choices">
        {!visible.length && <div className="empty">Không có bài phù hợp.</div>}
        {visible.map(p=><div className="pc-choice" key={p.id}>
          <label><Checkbox checked={ids.includes(p.id)} disabled={!ids.includes(p.id)&&ids.length>=26}
            onCheckedChange={checked=>select(checked===true?[...ids,p.id]:ids.filter(n=>n!==p.id))}/>
            <span><b>{p.title}</b><small>{p.code} · {p.topic}</small></span></label>
          <Level level={p.difficulty}/>
          <a href={'#/problem/'+p.code} target="_blank" rel="noreferrer" className="icon" aria-label={'Xem đề '+p.code}><ExternalLink/></a>
        </div>)}
      </div>
      <div className="row between"><span>Đã chọn {ids.length}/26 bài</span>
        <UiButton variant="default" size="default" className="btn primary" onClick={()=>apply(ids)}><Check/>Xác nhận chọn</UiButton></div>
    </div>
  </Modal>
}

function EditorPage({id}:{id?:string}) {
  const catalog = useApi<{items:Problem[]}>('problems')
  const saved = useApi<Config>(id?'contests/'+id+'/private':null)
  if (catalog.error||saved.error) return <Pending error={catalog.error||saved.error} retry={catalog.error?catalog.reload:saved.reload}>{back}</Pending>
  if (!catalog.data || (id&&!saved.data)) return <Pending label="Đang tải kho đề…"/>
  return <Editor items={catalog.data.items} value={saved.data??initial}/>
}

function Editor({items,value}:{items:Problem[];value:Config}) {
  const [form,set] = useState(value)
  const [immediate,now] = useState(!value.start)
  const [when,schedule] = useState(()=>inputTime(value.start?Date.parse(value.start):Date.now()+3600000))
  const [picker,show] = useState(false), [busy,lock] = useState(false), [error,warn] = useState('')
  const moving = useRef<number|null>(null)
  const ids = form.problem_ids
  const update = (changes:Partial<Config>)=>set({...form,...changes})
  function move(from:number,to:number){
    if(from===to||from<0||to<0||from>=ids.length||to>=ids.length)return
    const next=ids.slice()
    next.splice(to,0,next.splice(from,1)[0])
    update({problem_ids:next})
  }
  async function save(e:FormEvent<HTMLFormElement>){
    e.preventDefault()
    const publish=(e.nativeEvent as SubmitEvent).submitter?.getAttribute('value')!=='draft'
    if (publish&&!ids.length){warn('Hãy chọn ít nhất một bài thi.');return}
    if (form.freeze_minutes>=form.duration){warn('Thời gian đóng băng phải ngắn hơn thời lượng thi.');return}
    lock(true);warn('')
    try {
      const data={...form, start:immediate?null:when+':00+07:00', publish}
      const result=await api<Config>(value.id?'contests/'+value.id+'/private':'contests/private',data,
        undefined,value.id?'PATCH':'POST')
      go(result.published?'contests/'+result.id:'contests/mine')
    } catch(err){warn((err as Error).message);lock(false)}
  }
  return <>
    <div className="page-head"><div><h1>{value.id?'Chỉnh sửa cuộc thi':'Tạo cuộc thi riêng tư'}</h1>
      <p className="muted">Thi cá nhân · Chỉ tham gia qua liên kết mời · Không tính Rating</p></div>
      <UiButton asChild variant="outline"><a className="btn" href="#/contests/mine">Cuộc thi của tôi</a></UiButton></div>
    <form className="stack" onSubmit={save} aria-busy={busy}>
      <div className="pc-editor">
        <section className="card stack">
          <h2>Thông tin cuộc thi</h2>
          <label className="field">Tên cuộc thi<UiInput required maxLength={180} value={form.title}
            onInvalid={e=>e.currentTarget.setCustomValidity('Nhập tên cuộc thi để tiếp tục.')}
            onInput={e=>e.currentTarget.setCustomValidity('')}
            placeholder="Ví dụ: Luyện tập thuật toán tuần 5" onChange={e=>update({title:e.target.value})}/></label>
          <label className="field">Mô tả và điều lệ<UiTextarea rows={3} maxLength={5000} value={form.rules}
            onChange={e=>update({rules:e.target.value})}/></label>
          <label className="field">Bắt đầu<UiNativeSelect inline value={immediate?'now':'later'} onChange={e=>now(e.target.value==='now')}>
            <option value="now">Ngay khi mở phòng</option><option value="later">Hẹn giờ</option></UiNativeSelect></label>
          {!immediate && <label className="field">Giờ Việt Nam (GMT+7)<UiInput type="datetime-local" required
            value={when} onChange={e=>schedule(e.target.value)}/></label>}
          <div className="pc-numbers">
            <label className="field">Thời lượng (phút)<UiInput type="number" min={5} max={1440} required
              value={form.duration||''} onChange={e=>update({duration:Number(e.target.value)})}/></label>
            <label className="field">Đóng băng (phút cuối)<UiInput type="number" min={0} max={form.duration-1}
              value={form.freeze_minutes||''} placeholder="0" onChange={e=>update({freeze_minutes:Number(e.target.value)})}/></label>
          </div>
          <label className="field">Thể thức<UiNativeSelect inline value={form.format} onChange={e=>update({format:e.target.value})}>
            <option value="ICPC">ICPC · Số bài AC và thời gian phạt</option>
            <option value="IOI">IOI · Điểm tốt nhất từng nhóm test</option>
            <option value="VNOJ">VNOJ · Điểm tốt nhất từng bài</option>
          </UiNativeSelect></label>
          <label className="row ct-check"><Checkbox checked={form.participate}
            onCheckedChange={checked=>update({participate:checked===true})}/>Tôi cũng tham gia thi</label>
          <small>{form.participate?'Điểm của bạn sẽ có trong bảng xếp hạng.':'Bạn chỉ tổ chức và theo dõi cuộc thi.'}</small>
        </section>
        <section className="card stack">
          <div className="row between"><h2>Bộ đề · {ids.length}/26</h2>
            <UiButton variant="outline" size="default" className="btn soft" type="button" onClick={()=>show(true)}><Plus/>Thêm bài</UiButton></div>
          {ids.length===0 ? <div className="pc-empty"><LockKeyhole/><b>Chọn bài từ kho đề KTDOJ</b>
            <p>Thí sinh sẽ thấy danh sách bài khi cuộc thi bắt đầu.</p></div> :
            <small>Kéo thả hoặc dùng mũi tên để đổi thứ tự bài.</small>}
          {ids.map((id,i)=>{
            const p=items.find(o=>o.id===id)
            const letter=String.fromCharCode(65+i)
            return <div className="pc-order" key={id} draggable onDragStart={e=>{
              moving.current=i;e.dataTransfer.setData('text/plain',letter)
            }} onDragOver={e=>e.preventDefault()} onDragEnd={()=>{moving.current=null}}
              onDrop={e=>{e.preventDefault();if(moving.current!==null)move(moving.current,i)}}>
              <GripVertical/><span className="ct-letter">{letter}</span>
              <div>{p?<><a href={'#/problem/'+p.code} target="_blank" rel="noreferrer" className="ct-link">{p.title}</a>
                <small>{p.code} · {p.topic} · {p.difficulty}{form.format==='ICPC'?' · 1 điểm':p.points&&
                  <> · {p.points} điểm{p.scoring&&' · '+scoringLabels[p.scoring]}</>}</small></>:<span className="error">Bài không còn công khai</span>}</div>
              <div className="pc-actions">
                <UiButton variant="ghost" size="icon" className="icon" type="button" disabled={i===0} aria-label={'Đưa bài '+letter+' lên'} onClick={()=>move(i,i-1)}><ArrowUp/></UiButton>
                <UiButton variant="ghost" size="icon" className="icon" type="button" disabled={i===ids.length-1} aria-label={'Đưa bài '+letter+' xuống'} onClick={()=>move(i,i+1)}><ArrowDown/></UiButton>
                <UiButton variant="ghost" size="icon" className="icon" type="button" aria-label={'Bỏ bài '+letter} onClick={()=>update({problem_ids:ids.filter(n=>n!==id)})}><X/></UiButton>
              </div>
            </div>
          })}
        </section>
      </div>
      {error && <div role="alert" className="error">{error}</div>}
      <div className="row between">
        <UiButton asChild variant="outline"><a className="btn" href="#/contests/mine">Hủy</a></UiButton>
        <div className="row">
          {!value.published && <UiButton variant="outline" size="default" disabled={busy} className="btn" type="submit" value="draft">Lưu nháp</UiButton>}
          <UiButton variant="default" size="default" disabled={busy} className="btn primary" type="submit" value="publish">
            {value.published?(immediate?'Lưu và bắt đầu ngay':'Lưu thay đổi'):'Tạo cuộc thi'}</UiButton>
        </div>
      </div>
    </form>
    {picker && <ProblemPicker items={items} selected={ids} close={()=>show(false)} apply={problem_ids=>{
      update({problem_ids});show(false);warn('')
    }}/>}
  </>
}
