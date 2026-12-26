import { memo } from 'react'
import katex from 'katex'
import 'katex/dist/katex.min.css'

const formula = /(\${3}[^$]+\${3}|\$\$[^$]+\$\$|\$[^$\n]+\$|\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|~[^~\n]+~)/g

export default memo(function MathText({text}:{text:string}) {
  return <>{text.split(formula).map((part,i)=>{
    if(i%2===0 || part.length>4096 || i>800) return part
    const displayMode=part.startsWith('\\[') || part.startsWith('$$')&&!part.startsWith('$$$')
    const n=part.startsWith('$$$')?3:displayMode||part.startsWith('\\(')?2:1
    try {
      const html=katex.renderToString(part.slice(n,-n),{
        trust:false, strict:'ignore', displayMode, maxSize:20, maxExpand:300, throwOnError:true,
      })
      return <span key={i} dangerouslySetInnerHTML={{__html:html}}/>
    } catch {return part}
  })}</>
})
