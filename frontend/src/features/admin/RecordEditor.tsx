import { useState } from 'react'
import { ArrowLeft, KeyRound, Save, Trash2 } from 'lucide-react'
import { api, FormError, go, useApi } from '@/api/client'
import { Pending } from '@/Feedback'
import { ask } from '@/components/Confirm'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { NativeSelect } from '@/components/ui/native-select'
import { Textarea } from '@/components/ui/textarea'
import { Switch } from '@/components/ui/switch'
import { Checkbox } from '@/components/ui/checkbox'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import type { Item } from '../Manage'
import { notify } from './Workspace'

type Value=string|boolean|string[]
type Field={name:string;kind:string;label:string;value:Value;required?:boolean;help?:string;options?:string[][]}
type Schema={
  editable:boolean;deletable:boolean;version:string;groups:{title:string;fields:Field[]}[]
  history:{who:string;date:string;action:string}[]
}
type Props={item:Item;id:string;refresh:()=>void}
type Values=Record<string,Value>
const advanced=['is_superuser','groups','user_permissions']
const passwordFields:Field[]=[
  {name:'disable',label:'Vô hiệu hóa đăng nhập bằng mật khẩu',kind:'checkbox',value:false},
  {name:'password1',label:'Mật khẩu mới',kind:'password',required:true,value:''},
  {name:'password2',label:'Nhập lại mật khẩu',kind:'password',required:true,value:''},
]

function Multi({field,selected,change}:{field:Field;selected:string[];change:(v:Value)=>void}){
  const [query,search]=useState('')
  const options=field.options?.filter(([,name])=>name.toLowerCase().includes(query.toLowerCase()))||[]
  return <fieldset className="admin-multi">
    <legend>{field.label} · {selected.length} đã chọn</legend>
    <Input type="search" aria-label={'Tìm '+field.label} value={query} placeholder="Tìm trong danh sách…" onChange={e=>search(e.target.value)}/>
    <div>{options.map(([key,name])=><label key={key}><Checkbox checked={selected.includes(key)}
      onCheckedChange={on=>change(on?[...selected,key]:selected.filter(k=>k!==key))}/>{name}</label>)}
      {!options.length&&<small>Không có lựa chọn phù hợp.</small>}</div>
  </fieldset>
}

function Control({field,value,change,errors}:{field:Field;value:Value;change:(v:Value)=>void;errors?:string[]}){
  const {kind,name,label,help,options}=field
  if(kind==='hidden')return null
  const id='field-'+name
  const shared={id,name,'aria-invalid':!!errors,'aria-describedby':errors?id+'-error':undefined}
  const input={...shared,value:String(value??''),required:field.required,
    onChange:(e:React.ChangeEvent<HTMLInputElement|HTMLSelectElement|HTMLTextAreaElement>)=>change(e.target.value)}
  return <div className={'admin-field '+kind}>
    {kind!=='multiple'&&<label htmlFor={id}>{label}{field.required&&<span aria-hidden="true"> *</span>}</label>}
    {kind==='readonly'?<output id={id}>{String(value)||'—'}</output>:
      kind==='multiple'?<Multi field={field} selected={value as string[]} change={change}/>:
      kind==='select'?<NativeSelect inline {...input}>{options?.map(([key,name])=><option key={key} value={key}>{name}</option>)}</NativeSelect>:
      kind==='checkbox'?<Switch {...shared} checked={!!value} onCheckedChange={change}/>:
      kind==='textarea'||kind==='json'?<Textarea {...input} rows={kind==='json'?9:5} spellCheck={kind!=='json'}/>:
      <Input type={kind} {...input} step={kind==='number'?'any':kind==='datetime-local'?1:undefined} autoComplete={kind==='password'?'new-password':'off'}/>}
    {help&&<small>{help}</small>}
    {errors&&<small className="error" id={id+'-error'}>{errors.join(' ')}</small>}
  </div>
}

export function RecordEditor({item,id,refresh}:Props){
  const path='manage/resources/'+item.key+'/'+id
  const {data,error,reload}=useApi<Schema>(path)
  if(!data)return <Pending error={error} retry={reload}/>
  return <RecordForm {...{item,id,refresh,path,data}}/>
}

function RecordForm({item,id,refresh,path,data}:Props&{path:string;data:Schema}){
  const sections=data.groups.filter(g=>g.fields.some(f=>f.kind!=='hidden'&&f.name!=='is_staff'&&!advanced.includes(f.name)))
  const fields=data.groups.flatMap(g=>g.fields)
  const [values,set]=useState<Values>(()=>Object.fromEntries(fields.filter(f=>f.kind!=='readonly').map(f=>[f.name,f.value])))
  const [password,edit]=useState<Values>({})
  const [busy,lock]=useState(false)
  const [errors,report]=useState<Record<string,string[]>>({})
  const [tab,switchTab]=useState('details')
  const account=item.key==='auth.user'
  const creating=id==='new'
  const back=item.url||'#/manage'
  const isPassword=tab==='password'
  const isUser=account&&fields.some(f=>f.name==='is_staff')
  const extra=fields.filter(f=>advanced.includes(f.name))
  function render(field:Field){
    const name=field.name
    const current=isPassword?password:values
    return <Control key={name} field={field} value={current[name]??field.value} errors={errors[name]}
      change={v=>(isPassword?edit:set)(prev=>({...prev,[name]:v}))}/>
  }
  async function submit(operation:string){
    if(busy)return
    const prompt=operation==='delete'?'Xóa bản ghi này? Thao tác này không thể hoàn tác.':
      operation==='password'?'Xác nhận thay đổi cách đăng nhập của tài khoản này?':
      isUser&&fields.some(f=>['is_staff','is_active',...advanced].includes(f.name)&&JSON.stringify(values[f.name])!==JSON.stringify(f.value))
      ?'Xác nhận thay đổi trạng thái hoặc quyền tài khoản?':''
    if(prompt&&!await ask(prompt))return
    lock(true);report({})
    try{
      const result=await api(path,{version:data.version,operation,values:isPassword?password:values})
      notify(result.messages??[],operation==='delete'?'Đã xóa bản ghi.':'Đã lưu thay đổi.')
      if(account||item.key==='auth.group')refresh()
      go(back.slice(2))
    }catch(e){
      const issues=e instanceof FormError?e.fields:{__all__:[(e as Error).message]}
      report(issues)
      requestAnimationFrame(()=>{
        const invalid=document.querySelector<HTMLElement>('.admin-edit [aria-invalid=true]')
        if(invalid){invalid.closest('details')?.setAttribute('open','');invalid.focus()}
        else document.querySelector('.admin-edit [role=alert]')?.scrollIntoView({block:'center'})
      })
    }finally{lock(false)}
  }
  const buttons=<div className="admin-save row">
    <Button type="submit" disabled={busy}><Save/>{busy?'Đang lưu…':'Lưu thay đổi'}</Button>
    <Button asChild variant="outline"><a href={back}>Hủy</a></Button>
    {!isPassword&&data.deletable&&<Button type="button" variant="ghost" className="error" disabled={busy} onClick={()=>submit('delete')}><Trash2/>Xóa</Button>}
  </div>
  return <div className="admin-edit">
    <a href={back} className="link"><ArrowLeft size={16}/>{item.label}</a>
    <h1>{creating?'Thêm mới':'Chi tiết'} · {item.label}{!creating&&<small> #{id}</small>}</h1>
    <Tabs value={tab} onValueChange={value=>{switchTab(value);report({});edit({})}}>
      <TabsList>
        <TabsTrigger value="details">Thông tin</TabsTrigger>
        {!creating&&<TabsTrigger value="history">Lịch sử</TabsTrigger>}
        {account&&!creating&&data.editable&&<TabsTrigger value="password"><KeyRound/>Mật khẩu</TabsTrigger>}
      </TabsList>
      <form onSubmit={e=>{e.preventDefault();void submit(isPassword?'password':'save')}}>
        {Object.keys(errors).length>0&&<div className="notice error" role="alert">{Object.values(errors).flat().join(' ')}</div>}
        <TabsContent value="details">
          {sections.length>2&&<nav aria-label="Các phần của biểu mẫu" className="admin-sections">
            {sections.map(group=><Button key={group.title} type="button" size="sm" variant="outline"
              onClick={()=>{
                const heading=document.getElementById('admin-section-'+data.groups.indexOf(group))
                heading?.focus({preventScroll:true})
                heading?.scrollIntoView({block:'start'})
              }}>{group.title}</Button>)}
          </nav>}
          {isUser&&<section className="admin-box"><h2>Vai trò</h2>
            <NativeSelect inline aria-label="Vai trò" value={values.is_staff?'admin':'user'} onChange={e=>{
              const staff=e.target.value==='admin'
              set({...values,is_staff:staff,...(!staff&&extra.length?{is_superuser:false}:{})})
            }}><option value="user">User</option><option value="admin">Admin</option></NativeSelect>
            <p>Admin được vào khu vực quản trị theo các quyền đã cấp.</p>
          </section>}
          {data.groups.map((group,i)=>{
            const visible=group.fields.filter(f=>!(creating&&values.usable_password==='false'&&f.kind==='password')).filter(f=>!isUser||!['is_staff',...advanced].includes(f.name))
            if(!visible.some(f=>f.kind!=='hidden'))return null
            return <section key={i} className="admin-box"><h2 tabIndex={-1} id={'admin-section-'+i}>{group.title}</h2><div className="admin-grid">{visible.map(render)}</div></section>
          })}
          {isUser&&extra.length>0&&<details className="admin-box"><summary>Quyền nâng cao</summary>
            <div className="admin-grid">{extra.map(render)}</div></details>}
          {data.editable&&buttons}
        </TabsContent>
        <TabsContent value="password"><section className="admin-box"><div className="admin-grid">
          {passwordFields.filter(f=>!password.disable||f.name==='disable').map(render)}
        </div></section>{buttons}</TabsContent>
      </form>
      <TabsContent value="history"><section className="admin-box">
        {!data.history.length&&<p>Chưa có thao tác quản trị.</p>}
        {data.history.map((h,i)=><article key={i}><strong>{h.who}</strong> · <small>{h.date}</small><p>{h.action}</p></article>)}
      </section></TabsContent>
    </Tabs>
  </div>
}
