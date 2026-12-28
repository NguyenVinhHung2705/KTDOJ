import type { Value } from './ArrayMemory'
import type { Snapshot, Trace, TraceEvent, Operation } from './Visualize'

export type Player = ReturnType<typeof import('./Playback').usePlayback>
export type Structure = { id: string; name: string; items: Value[]; rows: string[] }
export type Scalar = { key: string; name: string; value: Value; prior: Value | undefined; frame: number }
export type View = 'auto' | 'array' | 'stack' | 'queue' | 'dp' | 'matrix' | 'graph' | 'tree' | 'calls' | 'bits' | 'tiles'
export type Binding = { view: View; ref: string; mark: string; cursor: string }
export const modes: Record<View, string> = {
  auto: 'Tự động', array: 'Mảng', stack: 'Ngăn xếp', queue: 'Hàng đợi', dp: 'Bảng DP',
  matrix: 'Ma trận kề', graph: 'Danh sách kề', tree: 'Cây', calls: 'Cây lời gọi', bits: 'Dãy bit', tiles:'Lưới ký tự',
}
export const isRef = (v?: Value): v is {ref:number} => !!v && typeof v === 'object'
export const display = (v?: Value) => v == null ? '—' : isRef(v) ? '#' + v.ref : String(v)
export const bitOp = (op:string) => ['<<','>>','&','|','^','~','__builtin_popcount','__builtin_popcountll'].includes(op)
export const gcdOp = (op:string) => op === 'gcd' || op === '__gcd'

export function inspect(s: Snapshot, before: Snapshot) {
  const scalars: Scalar[] = []
  const arrays: Structure[] = []
  const seen = new Set<string>()
  for (const f of [...s.frames].reverse()) {
    const prev = before.frames.find(x=>x.id===f.id)
    for (const [name,value] of Object.entries(f.vars)) {
      if (isRef(value)) {
        const id = String(value.ref)
        if (seen.has(id)) continue
        seen.add(id)
        const items = s.heap[id] ?? []
        const rows = items.length && items.every(isRef) ? items.map(v=>String(v.ref)) : []
        arrays.push({ id, name, items, rows })
      } else {
        scalars.push({name, key:f.id+':'+name, frame:f.id, value, prior:prev?.vars[name]})
      }
    }
  }
  return {scalars, arrays}
}

export function statsFor(data:Trace) {
  let comparisons = 0, swaps = 0, calls = 0, builtins = 0, loops = 0
  const structures: Record<string,string> = {}
  const totals = data.events.map(e=>{
    comparisons += e.comparisons ?? 0
    swaps += e.swaps ?? 0
    builtins += e.builtins ?? 0
    if (e.kind === 'call') calls++
    if (e.kind === 'loop') loops++
    loops += e.loops ?? 0
    Object.assign(structures, e.structures)
    return {comparisons, swaps, calls, builtins, loops}
  })
  return {structures, totals}
}

export function describeOperation(o:Operation) {
  if (gcdOp(o.op) || o.op==='lcm' || o.op.startsWith('__builtin'))
    return `${o.op}(${o.a}${o.b==null?'':', '+o.b}) = ${o.value}`
  if (o.op==='swap') return `${o.a} ↔ ${o.b}`
  if (o.op==='append') return `Thêm ${o.value} vào cuối`
  if (o.op==='pop') return `Lấy ${o.value} khỏi vị trí ${o.b}`
  return `${o.b==null?o.op+o.a:o.a+' '+o.op+' '+o.b} = ${o.value}`
}

export function explain(e:TraceEvent, scalars:Scalar[], arrays:Structure[], before:Snapshot, after:Snapshot) {
  const changed = scalars.filter(s=>s.prior!==s.value && s.value!=null)
  const diff = changed.slice(0,4).map(s=>s.name+' = '+display(s.value)).join(', ')
  const gcd = e.operations?.find(o=>gcdOp(o.op))
  if(e.coordinate){
    const {action,queue,row,column}=e.coordinate
    const q=arrays.find(a=>a.id===String(queue))
    const point='('+row+', '+column+')'
    return (action==='push'?'Thêm '+point+' vào cuối hàng đợi':'Lấy '+point+' từ đầu hàng đợi')+
      (q?' '+q.name+'. Còn '+q.items.length+' phần tử.':'.')
  }
  if (gcd) return `${gcd.op}(${gcd.a}, ${gcd.b}) trả về ${gcd.value}.${diff?' Ghi nhận '+diff+'.':''}`
  if (e.kind==='branch') {
    const test=e.operations?.at(-1)
    const label=test&&['<','>','<=','>=','==','!='].includes(test.op)
      ? `So sánh ${test.a} ${test.op} ${test.b}. ` : ''
    return label+(e.condition ? 'Điều kiện đúng. Chạy nhánh if.' : 'Điều kiện sai. Bỏ qua nhánh if.')
  }
  if (e.kind==='loop') return `Bắt đầu một lượt lặp${diff?' với '+diff:''}.`
  if (e.kind==='return') return e.label+(after.result!=null?' · Trả về '+display(after.result):'')
  if (e.kind==='print') {
    const text=after.output.slice(before.output.length)
    return text.trim()?'In ra “'+text.trim()+'”'+(text.endsWith('\n')?' rồi xuống dòng.':'.'):'Ghi khoảng trắng hoặc xuống dòng.'
  }
  const action=e.operations?.find(o=>o.op==='append'||o.op==='pop')
  if(action){
    const a=arrays.find(a=>a.id===String(action.a))
    if(a)return (action.op==='append'?'Thêm '+action.value+' vào cuối ':'Lấy '+action.value+' khỏi ')+a.name+
      '. '+a.name+' còn '+a.items.length+' phần tử.'
  }
  if (e.swaps) return 'Đổi vị trí hai giá trị trong cùng một bước.'
  if (diff && !e.grouped) return (e.kind==='input'?'Đọc đầu vào và gán ':'Cập nhật ')+diff+'.'
  for (const a of arrays) {
    for (const id of a.rows.length?a.rows:[a.id]) {
      const pos = Object.keys(e.accesses?.[id]??{}).find(i=>e.accesses?.[id][i]==='write')
      if (pos===undefined) continue
      const label = a.name+(a.rows.length?'['+a.rows.indexOf(id)+']':'')+'['+pos+']'
      const v = after.heap[id]?.[+pos]
      return v===undefined ? 'Xóa phần tử '+label+'.' : `${label} nhận giá trị ${display(v)}.`
    }
  }
  return e.label
}

export type Question = {at:number; prompt:string; answer:number; branch:boolean}
export function nextQuestion(data:Trace, start:number): Question | undefined {
  for(let at=start+1; at<data.events.length; at++) {
    const e=data.events[at], before=data.states[at], after=data.states[at+1]
    if (e.kind==='branch') return {at, prompt:'Điều kiện tại dòng '+e.line+' đúng hay sai?', answer:Number(e.condition), branch:true}
    if (!['assign','declare','loop','return'].includes(e.kind)) continue
    const {scalars,arrays}=inspect(after,before)
    const s=scalars.find(v=>v.value!==v.prior && typeof v.value==='number')
    if(s&&!e.grouped) return {at,prompt:`Sau dòng ${e.line}, ${s.name} bằng bao nhiêu?`,answer:Number(s.value),branch:false}
    if (e.kind==='return' && typeof after.result==='number')
      return {at,prompt:`Dòng ${e.line} trả về số nào?`,answer:after.result,branch:false}
    for(const a of arrays) for(const id of a.rows.length?a.rows:[a.id]){
      const index=Object.keys(e.accesses?.[id]??{}).find(k=>e.accesses?.[id][k]==='write')
      if(index!==undefined && typeof after.heap[id]?.[+index]==='number'){
        const name=a.name+(a.rows.length?'['+a.rows.indexOf(id)+']':'')+'['+index+']'
        return {at,prompt:`Sau dòng ${e.line}, ${name} bằng bao nhiêu?`,answer:Number(after.heap[id][+index]),branch:false}
      }
    }
  }
}
