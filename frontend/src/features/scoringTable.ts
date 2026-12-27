const heading = /^(?:#{1,6}\s*)?(?:scoring|chấm điểm|cách tính điểm|tính điểm|subtasks?)\s*:?$/i
const group = /^(?:subtasks?|nhóm(?: test)?)$/i
const points = /^(?:điểm|points?|score)$/i
const limits = /^(?:giới hạn|ràng buộc|constraints?|limits?)$/i

function cells(line:string) {
  return line.replace(/^\||\|$/g,'').split(/(?<!\\)\|/).map(s=>s.trim().replace(/\\\|/g,'|'))
}

// Earlier imports stored one paragraph per cell. Only regroup complete, identifiable rows.
export function splitScoring(text:string) {
  const lines=text.split(/\r?\n/)
  const values=lines.map((line,i)=>({value:line.trim(),i})).filter(l=>l.value)
  const at=(n:number)=>values[n]?.value??''
  for(let i=0;i<values.length;i++){
    if(!group.test(at(i))&&!at(i).includes('|'))continue
    let headers=cells(at(i)), next=i+2
    const rows:string[][]=[]
    if(headers.length>1&&headers.some(h=>group.test(h))){
      const divider=cells(at(i+1))
      if(divider.length!==headers.length||!divider.every(s=>/^:?-+:?$/.test(s)))continue
      while(at(next).includes('|')){
        const row=cells(at(next))
        if(row.length!==headers.length)break
        rows.push(row)
        next++
      }
    }else if(group.test(at(i))&&points.test(at(i+1))&&limits.test(at(i+2))){
      headers=[at(i),at(i+1),at(i+2)]
      next=i+3
      while(/^\$?\d+\$?$/.test(at(next))&&/^\$?\d+(?:[.,]\d+)?%?\$?$/.test(at(next+1))&&at(next+2)){
        rows.push([at(next),at(next+1),at(next+2)])
        next+=3
      }
    }
    if(!rows.length)continue
    const start=heading.test(at(i-1))?i-1:i
    const before=lines.slice(0,values[start].i).join('\n').trimEnd()
    const after=lines.slice(values[next-1].i+1).join('\n').trimStart()
    const notes=after.match(/^(?:#{1,6}[ \t]*)?(?:notes?|ghi chú|giải thích(?: ví dụ)?)[ \t]*:?[ \t]*\n([\s\S]+)/i)?.[1].trimStart()??''
    return {text:[before,notes?'':after].filter(Boolean).join('\n'),notes,headers,rows,
      legacy:group.test(at(i))?{start:values[i].i,end:values[next-1].i}:undefined}
  }
  return {text,notes:'',headers:[],rows:[]}
}

// Compact earlier VNOJ drafts in the editor without changing the stored source.
export function compactVnoj(text:string) {
  if(!/\n[ \t]*\r?\n/.test(text))return text
  const {legacy,headers,rows}=splitScoring(text)
  const lines=text.split(/\r?\n/)
  if(legacy){
    const table=[headers,headers.map(()=>'---'),...rows].map(row=>
      '| '+row.map(cell=>cell.replaceAll('|','\\|')).join(' | ')+' |')
    lines.splice(legacy.start,legacy.end-legacy.start+1,...table)
  }
  return lines.filter(line=>line.trim()).join('\n')
}
