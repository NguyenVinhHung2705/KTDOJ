import type { Completion, CompletionContext } from '@codemirror/autocomplete'
import type { Tree } from '@lezer/common'
import { languageName, type Language } from '../languages'

type Extra = Exclude<Language,'CPP17'|'PY3'>

function words(type:string, names:string):Completion[] {
  return names.split(' ').map(label=>({label,type}))
}

const builtins:Record<Extra,Completion[]>={
  C11:[
    ...words('keyword','auto break case const continue default do else enum extern for goto if inline register restrict return sizeof static struct switch typedef union volatile while'),
    ...words('type','void char short int long float double signed unsigned size_t _Bool bool int32_t int64_t uint64_t FILE'),
    ...words('function','printf scanf puts fgets getchar putchar fprintf fscanf sscanf sprintf snprintf strlen strcpy strcmp strcat memcpy memset memmove malloc calloc realloc free qsort bsearch abs sqrt pow ceil floor'),
    ...words('constant','NULL EOF stdin stdout stderr true false'),
  ],
  JAVA:[
    ...words('keyword','abstract boolean break byte case catch char class const continue default do double else enum extends final finally float for if implements import instanceof int interface long new null private protected public return short static super switch this throw throws try void while var true false'),
    ...words('class','System String Integer Long Double Character Boolean Math Arrays Collections StringBuilder Scanner BufferedReader InputStreamReader StringTokenizer PrintWriter ArrayList ArrayDeque HashMap HashSet TreeMap TreeSet PriorityQueue BigInteger IOException'),
    ...words('function','main'),
  ],
  RUST:[
    ...words('keyword','as async await break const continue crate dyn else enum extern false fn for if impl in let loop match mod move mut pub ref return self static struct super trait true type unsafe use where while'),
    ...words('type','bool char str i8 i16 i32 i64 i128 isize u8 u16 u32 u64 u128 usize f32 f64 String Vec HashMap HashSet BTreeMap VecDeque BinaryHeap Option Result'),
    ...words('function','main Some None Ok Err println! print! eprintln! format! vec! assert! panic! read_line'),
    ...words('namespace','std io'),
  ],
  PAS:[
    ...words('keyword','program uses const var type begin end array of record if then else for to downto do while repeat until case function procedure exit break continue and or not xor mod div shl shr true false'),
    ...words('type','integer longint int64 qword byte word real double extended boolean string ansistring char'),
    ...words('function','read readln write writeln inc dec ord chr abs sqr sqrt round trunc length setlength fillchar copy pos delete insert low high eof halt'),
  ],
}

const members:Partial<Record<Extra,Record<string,string>>>={
  JAVA:{
    System:'in out err arraycopy currentTimeMillis',
    out:'print println printf flush', err:'print println printf',
    Math:'abs min max sqrt pow floor ceil round log sin cos',
    Arrays:'sort fill binarySearch copyOf asList equals',
    Collections:'sort reverse min max binarySearch',
    Integer:'parseInt valueOf MAX_VALUE MIN_VALUE', Long:'parseLong valueOf MAX_VALUE MIN_VALUE',
  },
  RUST:{
    std:'io cmp collections str mem iter fmt', io:'stdin stdout BufReader BufWriter Read Write',
    Vec:'new with_capacity from', String:'new from with_capacity', cmp:'min max Ordering',
    collections:'HashMap HashSet BinaryHeap VecDeque BTreeMap BTreeSet',
  },
}

// Java and Rust expose declaration nodes. C and Pascal use stream parsers
// which mark identifiers but do not construct a declaration tree.
export function extraOptions(lang:Extra, context:CompletionContext, tree:Tree, from:number, member:RegExpExecArray|null) {
  if(member){
    const [,name,op]=member
    const group=members[lang]
    if(!group||!Object.hasOwn(group,name)||op!==(lang==='JAVA'?'.':'::'))return []
    return words('property',group[name])
  }
  const options=new Map<string,Completion>()
  for(const item of builtins[lang])options.set(item.label,{...item,detail:languageName(lang)})
  tree.iterate({to:from,enter(ref){
    if(ref.from>=from)return false
    if(ref.name==='Block'&&ref.to<from)return false
    const declaration=lang==='JAVA'?'Definition':lang==='RUST'?'BoundIdentifier':'variableName'
    if(ref.name!==declaration&&ref.name!=='variableName.definition')return
    const label=context.state.sliceDoc(ref.from,ref.to)
    if(!label||options.has(label))return
    const parent=ref.node.parent?.name
    const fn=parent==='FunctionItem'||parent==='MethodDeclaration'||ref.name==='variableName.definition'
    options.set(label,{label,type:fn?'function':'variable',detail:'Trong mã nguồn',boost:5})
  }})
  return Array.from(options.values())
}
