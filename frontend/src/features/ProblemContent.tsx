import {Table as UiTable} from '@/components/ui/table'
import { Fragment, memo, type ReactNode } from 'react'
import MathText from './MathText'
import { splitScoring } from './scoringTable'

export default memo(function ProblemContent({statement,input,output,children,compact=false}:{
  statement:string; input:string; output:string; children?:ReactNode; compact?:boolean
}){
  const parts=[statement,input,output].map(splitScoring)
  const prose=(text:string)=>compact?text.replace(/\r?\n(?:[ \t]*\r?\n)+/g,'\n'):text
  return <>
    {parts.map(({text},i)=><Fragment key={i}>
      {i>0&&<h3>{i===1?'Dữ liệu vào':'Dữ liệu ra'}</h3>}
      <div className="prose"><MathText text={prose(text)}/></div>
    </Fragment>)}
    {parts.map(({headers,rows},i)=>rows.length>0&&<section key={i} className="problem-scoring">
      <h3>Scoring</h3>
      <div className="table-wrap"><UiTable embedded aria-label="Điểm và giới hạn theo subtask">
        <thead><tr>{headers.map((h,j)=><th key={j} scope="col"><MathText text={h}/></th>)}</tr></thead>
        <tbody>{rows.map((row,r)=><tr key={r}>{row.map((cell,c)=>
          <td key={c}><MathText text={cell}/></td>)}</tr>)}</tbody>
      </UiTable></div>
    </section>)}
    {children}
    {parts.map(({notes},i)=>notes&&<Fragment key={i}>
      <h3>Ghi chú</h3>
      <div className="prose"><MathText text={prose(notes)}/></div>
    </Fragment>)}
  </>
})
