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
const back = <a className="btn" href="#/contests">Lịch thi</a>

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
    if (busy || (confirmText && !window.confirm(confirmText)))return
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
      {upcoming && <a className="btn" href={'#/contests/'+id+'/edit'}>Chỉnh sửa cuộc thi</a>}
    </div>
    {controls.url && <>
      <div className="row ct-inline">
        <input ref={link} aria-label="Liên kết mời" readOnly value={controls.url} onFocus={e=>e.target.select()}/>
        <button className="btn primary" disabled={busy} onClick={copy}><Copy/>Sao chép liên kết</button>
        <button className="btn" disabled={busy} onClick={()=>act('invite/rotate',{},'Đã tạo liên kết mới.',
          'Liên kết cũ sẽ hết hiệu lực. Thành viên hiện tại vẫn được tham gia. Tạo lại liên kết?')}><RefreshCw/>Tạo lại</button>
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
        {upcoming && m.id!==ownEntry && <button className="btn danger" disabled={busy}
          onClick={()=>act('remove',{entry:m.id},'Đã loại thí sinh.', 'Loại '+m.name+' và chặn tham gia lại phòng này?')}>Loại</button>}
      </div>)}
    </details>
    {controls.url && <div className="row ct-inline">
      <input aria-label="Thông báo mới" disabled={busy} placeholder="Viết thông báo cho thí sinh" value={message}
        maxLength={2000} onChange={e=>write(e.target.value)}/>
      <button disabled={busy||!message.trim()} className="btn" onClick={()=>act('announce',{text:message},'Đã đăng thông báo.')}>Đăng thông báo</button>
      <button className="btn danger" disabled={busy} onClick={()=>act('cancel',{},'Đã hủy cuộc thi.',
        'Hủy cuộc thi? Mọi người sẽ không thể nộp bài hoặc tham gia nữa.')}>Hủy cuộc thi</button>
    </div>}
  </section>
}

export function PrivatePage({ user, parts, requireLogin }:PageProps) {
  if (!user) return <div className="card stack">
    <h1>{parts[0]==='invite'?'Lời mời tham gia cuộc thi':'Cuộc thi riêng tư'}</h1>
    <p>Đăng nhập để tiếp tục. Bạn sẽ quay lại đây sau khi đăng nhập.</p>
    <div className="row"><button className="btn primary" onClick={requireLogin}>Đăng nhập</button>{back}</div>
  </div>
  if (parts[0] === 'invite') return <Invitation token={parts[1] || ''}/>
  if (parts[1] === 'mine') return <MyRooms/>
  return <EditorPage id={parts[1]==='new' ? undefined : parts[1]}/>
}

function MyRooms() {
  const { data, error } = useApi<{items:Listing[]}>('contests/mine', 15000)
  return <>
    <div className="page-head"><h1>Cuộc thi của tôi</h1><div className="row">{back}
      <a className="btn primary" href="#/contests/new"><Plus/>Tạo cuộc thi</a></div></div>
    {error && <div className="error">{error}</div>}
    {!data && !error && <div className="empty">Đang tải…</div>}
    {data && !data.items.length && <div className="card empty">Bạn chưa tạo hoặc tham gia cuộc thi riêng tư nào.</div>}
    {data?.items.map(r => <article className="card row between" key={r.id}>
      <div className="ct-summary">
        <div className="row ct-tags"><span className={'ct-status ct-'+r.status}>{states[r.status]}</span>
          <span>{r.owner?'Chủ phòng':'Thí sinh'}</span><span>{r.format} · {r.count} bài</span></div>
        <h2>{r.title}</h2>
        {r.status!=='draft' && <small>{timeVN(r.start)} – {timeVN(r.end)} (GMT+7) · {r.joined} thí sinh</small>}
      </div>
      <a className="btn" href={'#/contests/'+r.id+(r.status==='draft'?'/edit':'')}>
        {r.status==='draft'?'Tiếp tục soạn':'Mở phòng'}</a>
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
    {!room && !error && <p>Đang kiểm tra lời mời…</p>}
    {room && <>
      <h1>{room.title}</h1>
      <div className="row ct-tags"><b>{room.host}</b> · {room.format} · {room.count} bài · Không Rating</div>
      <p className="ct-text">{room.rules}</p>
      <p>{timeVN(room.start)} – {timeVN(room.end)} (GMT+7)</p>
      <p className="muted">Tất cả thí sinh kết thúc cùng giờ. Nếu vào muộn, bạn chỉ còn thời gian thi còn lại.</p>
    </>}
    <div className="row">{room && (room.joined || room.owner
      ? <a className="btn primary" href={'#/contests/'+room.id}>Vào phòng</a>
      : <button className="btn primary" disabled={busy} onClick={join}>Tham gia</button>)}{back}</div>
  </section>
}

function ProblemPicker({ items, selected, close, apply }:{
  items:Problem[]; selected:number[]; close:()=>void; apply:(ids:number[])=>void
}) {
  const ref = useRef<HTMLDialogElement>(null)
  const [ids,select] = useState(selected)
  const [q,search] = useState(''), [level,setLevel] = useState(''), [topic,setTopic] = useState('')
  const [status,setStatus] = useState('')
  useEffect(()=>{ref.current?.showModal()},[])
  const query = normalize(q.trim())
  const visible = items.filter(p=>(!level||p.difficulty===level)&&(!topic||p.topic===topic)
    &&(!status||(p.status||'new')===status)&&normalize(p.code+' '+p.title+' '+p.topic).includes(query))
  return <dialog className="pc-picker" ref={ref} aria-label="Chọn bài từ kho đề" onCancel={close}>
    <div className="stack">
      <div className="row between"><h2>Chọn bài từ kho đề</h2>
        <button className="icon" aria-label="Đóng" onClick={close}><X/></button></div>
      <div className="ct-filters">
        <input type="search" placeholder="Tên, mã bài hoặc chủ đề" aria-label="Tên hoặc mã bài" value={q} onChange={e=>search(e.target.value)}/>
        <select aria-label="Chủ đề" value={topic} onChange={e=>setTopic(e.target.value)}>
          <option value="">Mọi chủ đề</option>{topicOptions(items)}
        </select>
        <select aria-label="Độ khó" value={level} onChange={e=>setLevel(e.target.value)}>
          <option value="">Mọi độ khó</option>{['Dễ','Trung bình','Khó'].map(l=><option key={l}>{l}</option>)}
        </select>
        <select aria-label="Trạng thái giải" value={status} onChange={e=>setStatus(e.target.value)}>
          <option value="">Mọi trạng thái</option><option value="solved">Đã giải</option>
          <option value="tried">Đã thử</option><option value="new">Chưa thử</option>
        </select>
      </div>
      <div className="pc-choices">
        {!visible.length && <div className="empty">Không có bài phù hợp.</div>}
        {visible.map(p=><div className="pc-choice" key={p.id}>
          <label><input type="checkbox" checked={ids.includes(p.id)} disabled={!ids.includes(p.id)&&ids.length>=26}
            onChange={e=>select(e.target.checked?[...ids,p.id]:ids.filter(n=>n!==p.id))}/>
            <span><b>{p.title}</b><small>{p.code} · {p.topic}</small></span></label>
          <Level level={p.difficulty}/>
          <a href={'#/problem/'+p.code} target="_blank" rel="noreferrer" className="icon" aria-label={'Xem đề '+p.code}><ExternalLink/></a>
        </div>)}
      </div>
      <div className="row between"><span>Đã chọn {ids.length}/26 bài</span>
        <button className="btn primary" onClick={()=>apply(ids)}><Check/>Xác nhận chọn</button></div>
    </div>
  </dialog>
}

function EditorPage({id}:{id?:string}) {
  const catalog = useApi<{items:Problem[]}>('problems')
  const saved = useApi<Config>(id?'contests/'+id+'/private':null)
  if (catalog.error||saved.error) return <div className="error">{catalog.error||saved.error} {back}</div>
  if (!catalog.data || (id&&!saved.data)) return <div className="empty">Đang tải kho đề…</div>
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
      <a className="btn" href="#/contests/mine">Cuộc thi của tôi</a></div>
    <form className="stack" onSubmit={save}>
      <div className="pc-editor">
        <section className="card stack">
          <h2>Thông tin cuộc thi</h2>
          <label className="field">Tên cuộc thi<input required maxLength={180} value={form.title}
            placeholder="Ví dụ: Luyện tập thuật toán tuần 5" onChange={e=>update({title:e.target.value})}/></label>
          <label className="field">Mô tả và điều lệ<textarea rows={3} maxLength={5000} value={form.rules}
            onChange={e=>update({rules:e.target.value})}/></label>
          <label className="field">Bắt đầu<select value={immediate?'now':'later'} onChange={e=>now(e.target.value==='now')}>
            <option value="now">Ngay khi mở phòng</option><option value="later">Hẹn giờ</option></select></label>
          {!immediate && <label className="field">Giờ Việt Nam (GMT+7)<input type="datetime-local" required
            value={when} onChange={e=>schedule(e.target.value)}/></label>}
          <div className="pc-numbers">
            <label className="field">Thời lượng (phút)<input type="number" min={5} max={1440} required
              value={form.duration||''} onChange={e=>update({duration:Number(e.target.value)})}/></label>
            <label className="field">Đóng băng (phút cuối)<input type="number" min={0} max={form.duration-1}
              value={form.freeze_minutes||''} placeholder="0" onChange={e=>update({freeze_minutes:Number(e.target.value)})}/></label>
          </div>
          <label className="field">Thể thức<select value={form.format} onChange={e=>update({format:e.target.value})}>
            <option value="ICPC">ICPC · Số bài AC và thời gian phạt</option>
            <option value="IOI">IOI · Điểm tốt nhất từng nhóm test</option>
            <option value="VNOJ">VNOJ · Điểm tốt nhất từng bài</option>
          </select></label>
          <label className="row ct-check"><input type="checkbox" checked={form.participate}
            onChange={e=>update({participate:e.target.checked})}/>Tôi cũng tham gia thi</label>
          <small>{form.participate?'Điểm của bạn sẽ có trong bảng xếp hạng.':'Bạn chỉ tổ chức và theo dõi cuộc thi.'}</small>
        </section>
        <section className="card stack">
          <div className="row between"><h2>Bộ đề · {ids.length}/26</h2>
            <button className="btn soft" type="button" onClick={()=>show(true)}><Plus/>Thêm bài</button></div>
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
                <button className="icon" type="button" disabled={i===0} aria-label={'Đưa bài '+letter+' lên'} onClick={()=>move(i,i-1)}><ArrowUp/></button>
                <button className="icon" type="button" disabled={i===ids.length-1} aria-label={'Đưa bài '+letter+' xuống'} onClick={()=>move(i,i+1)}><ArrowDown/></button>
                <button className="icon" type="button" aria-label={'Bỏ bài '+letter} onClick={()=>update({problem_ids:ids.filter(n=>n!==id)})}><X/></button>
              </div>
            </div>
          })}
        </section>
      </div>
      {error && <div role="alert" className="error">{error}</div>}
      <div className="row between">
        <a className="btn" href="#/contests/mine">Hủy</a>
        <div className="row">
          {!value.published && <button disabled={busy} className="btn" type="submit" value="draft">Lưu nháp</button>}
          <button disabled={busy} className="btn primary" type="submit" value="publish">
            {value.published?(immediate?'Lưu và bắt đầu ngay':'Lưu thay đổi'):'Tạo cuộc thi'}</button>
        </div>
      </div>
    </form>
    {picker && <ProblemPicker items={items} selected={ids} close={()=>show(false)} apply={problem_ids=>{
      update({problem_ids});show(false);warn('')
    }}/>}
  </>
}
