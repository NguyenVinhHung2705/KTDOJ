// Isometric construction lines and six treads, drawn at a fixed aspect ratio.
export function LearnStairs(){
  return <svg aria-hidden="true" className="lr-stairs" viewBox="0 0 480 260" fill="none">
    <defs>
      <pattern id="lr-grid" width="92" height="34" patternUnits="userSpaceOnUse">
        <path d="M0 0 92 34M0 34 92 0" stroke="#dbd7d5" strokeWidth=".7"/>
      </pattern>
      <linearGradient id="lr-fade">
        <stop stopColor="white" stopOpacity="0"/><stop offset=".24" stopColor="white"/>
        <stop offset=".87" stopColor="white"/><stop offset="1" stopColor="white" stopOpacity="0"/>
      </linearGradient>
      <mask id="lr-paper"><rect width="480" height="260" fill="url(#lr-fade)"/></mask>
    </defs>
    <g mask="url(#lr-paper)">
      <rect width="480" height="260" fill="url(#lr-grid)"/>
      <g stroke="#b5aba8" strokeWidth=".85" strokeDasharray="4 4">
        <path d="M13 215 459 50M54 174 285 259M376 87V242M100 129V252M302 8V190M32 214 453 214"/>
      </g>
      <path d="M59 206 340 102 442 140 162 244Z" fill="#342531" opacity=".07"/>
      {[0,1,2,3,4,5].map(i=>{
        const h=10+i*11
        const red=i>=4
        return <g key={i} transform={'translate('+(54+46*i)+' '+(194-28*i)+')'}
          stroke={red?'#8e1520':'#928786'} strokeWidth="1.15" strokeLinejoin="round">
          <path d={`M0 0l92 34v${i?11:10}L0 ${i?11:10}Z`} fill={red?'#b91e2a':'#f6f4f2'}/>
          <path d={`M92 34l46 -17v${h}l-46 17Z`} fill={red?'#841521':'#d8d2d0'}/>
          <path d="M0 0 46 -17 138 17 92 34Z" fill={red?'#eb4247':'white'}/>
          <path d="M4 0 92 32 133 17" stroke={red?'#ff9795':'#e4dcda'}/>
          <path d="M46 17 92 0" stroke={red?'white':'#ad202a'} strokeWidth="2" strokeDasharray="4 4"/>
        </g>
      })}
      <g stroke="#a41c29" strokeWidth="1.5">
        <path d="M46 167 276 27M46 161v12M276 21v12" strokeWidth=".8"/>
        <path d="M20 193h10m-5 -5v10M411 171h10m-5 -5v10M157 48h10m-5 -5v10"/>
      </g>
      <ellipse cx="353" cy="62" rx="10" ry="4" fill="white"/>
      <path d="M353 62V8" stroke="#352e31" strokeWidth="3"/>
      <path d="M354 10c20 -11 29 11 52 1l-9 13 9 12c-22 10 -32 -12 -52 -1Z" fill="#b81926"/>
      <path d="M364 21l7 6 11 -10" stroke="white" strokeWidth="2.8" strokeLinejoin="round"/>
    </g>
  </svg>
}
