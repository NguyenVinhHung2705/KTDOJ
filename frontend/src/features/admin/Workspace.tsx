import { useState, type ReactNode } from 'react'
import { ArrowLeft, ArrowUpDown, BookOpen, ClipboardList, CloudDownload, GraduationCap, LayoutDashboard, PanelLeft, Plus, Search, Server, Trophy, Users } from 'lucide-react'
import { toast } from 'sonner'
import { api, go, useApi, type PageProps } from '@/api/client'
import { ask } from '@/components/Confirm'
import { Button } from '@/components/ui/button'
import { Checkbox } from '@/components/ui/checkbox'
import { Input } from '@/components/ui/input'
import { NativeSelect } from '@/components/ui/native-select'
import { Sheet, SheetContent, SheetTitle, SheetTrigger } from '@/components/ui/sheet'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Pending } from '@/Feedback'
import type { Item, Section } from '../Manage'
import { RecordEditor } from './RecordEditor'
import './workspace.css'

const icons:Record<string,typeof BookOpen>={problems:BookOpen,contests:Trophy,judge:Server,people:Users,learning:GraduationCap,activity:ClipboardList}
type Message={text:string;level:string}
export function notify(messages:Message[],fallback:string){
  if(!messages.length)toast.success(fallback)
  for(const m of messages.slice(0,5)){
    if(m.level==='error')toast.error(m.text)
    else if(m.level==='warning')toast.warning(m.text)
    else toast.success(m.text)
  }
  if(messages.length>5)toast.info('Còn '+(messages.length-5)+' thông báo khác.')
}

export function AdminWorkspace({sections,parts,children,refresh}:PageProps & {sections:Section[];children:ReactNode}){
  const [compact,setCompact]=useState(()=>{try{return localStorage.getItem('ktdoj:admin-compact')==='1'}catch{return false}})
  const [sheet,setSheet]=useState(false)
  const [page,key,id]=parts
  const list=sections.flatMap(group=>group.items)
  const item=list.find(entry=>entry.key===key)
  const importing=page==='imports'
  const links=<nav aria-label="Điều hướng quản trị">
    <a href="#/manage" aria-current={!importing&&!key?'page':undefined}><LayoutDashboard/>Tổng quan</a>
    {list.some(entry=>entry.key==='problems.problem'&&entry.add)&&<a href="#/imports" aria-current={importing?'page':undefined}><CloudDownload/>Nhập đề và sinh test</a>}
    {sections.map(group=>{
      const Icon=icons[group.key]||ClipboardList
      return <section key={group.key}><h3><Icon/>{group.title}</h3>
        {group.items.map(entry=><a key={entry.key} href={entry.url||entry.add!}
          aria-current={!importing&&entry.key===key?'page':undefined}>{entry.label}</a>)}
      </section>
    })}
  </nav>
  return <div className={'admin-workspace'+(compact?' collapsed':'')}>
    <aside className="admin-rail">
      <Button variant="ghost" size="icon" title={compact?'Mở điều hướng':'Thu gọn điều hướng'} aria-expanded={!compact}
        onClick={()=>{setCompact(!compact);try{localStorage.setItem('ktdoj:admin-compact',compact?'0':'1')}catch{/* session only */}}}><PanelLeft/></Button>
      {!compact?links:<nav aria-label="Lối tắt quản trị"><a href="#/manage" title="Tổng quan"><LayoutDashboard/></a>
        {sections.map(group=>{const Icon=icons[group.key]||ClipboardList
          return <a key={group.key} title={group.title} aria-label={group.title} href={group.items[0].url||group.items[0].add!}><Icon/></a>})}
      </nav>}
    </aside>
    <div className="admin-work">
      <div className="admin-mobile"><Sheet open={sheet} onOpenChange={setSheet}>
        <SheetTrigger asChild><Button variant="outline"><PanelLeft/>Điều hướng quản trị</Button></SheetTrigger>
        <SheetContent side="left" className="admin-rail mobile" aria-describedby={undefined}>
          <SheetTitle>Quản trị</SheetTitle>{links}
        </SheetContent>
      </Sheet></div>
      {importing||!key?children:!item?<p role="alert" className="error">Không tìm thấy mục quản trị được cấp quyền.</p>:
        id?<RecordEditor item={item} id={id} refresh={refresh}/>:<Collection item={item}/>}
    </div>
  </div>
}

type Response={
  columns:{key:string;label:string;sortable:boolean}[]
  rows:{id:number;cells:string[]}[]
  search:boolean;filters:{key:string;label:string;options:string[][]}[]
  actions:{key:string;label:string}[]
  count:number;page:number;pages:number
}
function Collection({item}:{item:Item}){
  const query=new URLSearchParams(location.hash.split('?')[1])
  const base='manage/resources/'+item.key
  const {data,error,reload}=useApi<Response>(base+'?'+query)
  const [selected,select]=useState<number[]>([])
  const [busy,setBusy]=useState(false)
  function change(key:string,value:string){
    if(key!=='page')query.delete('page')
    if(value)query.set(key,value)
    else query.delete(key)
    go('manage/'+item.key+(query.size?'?'+query:''))
  }
  async function apply(action:{key:string;label:string}){
    if(busy||!await ask(action.label+' cho '+selected.length+' bản ghi đã chọn?'))return
    setBusy(true)
    try{
      const result=await api<{messages:Message[]}>(base,{action:action.key,ids:selected})
      notify(result.messages,'Đã xử lý '+selected.length+' bản ghi.')
      select([]);reload()
    }catch(e){toast.error((e as Error).message)}finally{setBusy(false)}
  }
  if(!data)return <Pending error={error} retry={reload}/>
  const actions=data.actions.length>0
  return <div className="admin-records">
    <div className="row between"><h1>{item.label} <small className="muted">/ {data.count}</small></h1>
      {item.add&&<Button asChild><a href={item.add}><Plus/>Thêm mới</a></Button>}</div>
    <div className="admin-box">
      <div className="admin-filters">
        {data.search&&<form onSubmit={e=>{e.preventDefault();change('q',String(new FormData(e.currentTarget).get('q')).trim())}}>
          <Input aria-label="Tìm bản ghi" name="q" defaultValue={query.get('q')||''} maxLength={100} placeholder="Tìm trong danh sách…"/>
          <Button size="icon" variant="outline" aria-label="Tìm"><Search/></Button>
        </form>}
        {data.filters.map(f=><NativeSelect inline key={f.key} aria-label={f.label} value={query.get(f.key)||''} onChange={e=>change(f.key,e.target.value)}>
          <option value="">{f.label}</option>{f.options.map(([id,label])=><option value={id} key={id}>{label}</option>)}
        </NativeSelect>)}
        {query.size>0&&<Button asChild variant="link"><a href={item.url!}>Xóa bộ lọc</a></Button>}
      </div>
      {selected.length>0&&<div className="row admin-actions"><b>Đã chọn {selected.length}</b>
        {data.actions.map(a=><Button key={a.key} disabled={busy} variant="outline" onClick={()=>apply(a)}>{a.label}</Button>)}</div>}
      <Table aria-label={item.label}>
        <TableHeader><TableRow>
          {actions&&<TableHead><Checkbox aria-label="Chọn cả trang" disabled={!data.rows.length||busy} checked={selected.length>0&&selected.length===data.rows.length}
            onCheckedChange={on=>select(on?data.rows.map(row=>row.id):[])}/></TableHead>}
          {data.columns.map(col=>{
            const order=query.get('order')
            return <TableHead key={col.key} aria-sort={order===col.key?'ascending':order==='-'+col.key?'descending':undefined}>
              {col.sortable?<Button size="sm" variant="ghost" onClick={()=>change('order',order===col.key?'-'+col.key:col.key)}>{col.label}<ArrowUpDown/></Button>:col.label}
            </TableHead>
          })}
        </TableRow></TableHeader>
        <TableBody>{data.rows.map(row=><TableRow key={row.id} data-state={selected.includes(row.id)?'selected':undefined}>
          {actions&&<TableCell><Checkbox aria-label={'Chọn bản ghi '+row.id} disabled={busy} checked={selected.includes(row.id)}
            onCheckedChange={on=>select(on?[...selected,row.id]:selected.filter(i=>i!==row.id))}/></TableCell>}
          {row.cells.map((value,i)=><TableCell key={data.columns[i].key} data-column={data.columns[i].key}>
            {i===0?<a className="link" href={item.url+'/'+row.id}>{value||'#'+row.id}</a>:value||'—'}
          </TableCell>)}
        </TableRow>)}</TableBody>
      </Table>
      {!data.rows.length&&<p className="empty">Không có bản ghi phù hợp.</p>}
      {data.pages>1&&<div className="row admin-pager">
        <Button variant="outline" disabled={data.page<=1} onClick={()=>change('page',String(data.page-1))}><ArrowLeft/>Trước</Button>
        <span>Trang {data.page} / {data.pages}</span>
        <Button variant="outline" disabled={data.page>=data.pages} onClick={()=>change('page',String(data.page+1))}>Sau</Button>
      </div>}
    </div>
  </div>
}
