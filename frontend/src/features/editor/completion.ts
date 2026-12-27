import {
  completionStatus, insertCompletionText, pickedCompletion, type Completion, type CompletionContext, type CompletionSource,
} from '@codemirror/autocomplete'
import { isolateHistory } from '@codemirror/commands'
import type { EditorState } from '@codemirror/state'
import type { EditorView } from '@codemirror/view'
import { ensureSyntaxTree, syntaxTree } from '@codemirror/language'
import { globalCompletion, localCompletionSource } from '@codemirror/lang-python'
import type { SyntaxNode, Tree } from '@lezer/common'
import type { Language } from '../useDraft'
import type { Snippet } from './Snippets'
import { cppMembers, cppOptions, pyMembers, pyOptions, std } from './catalog'
import { extraOptions } from './extraCompletion'

type SymbolInfo = { option:Completion; receiver?:string }
const identifier=/[\p{L}_][\p{L}\p{N}_]*$/u
const validFor=/^[\p{L}\p{N}_]*$/u
const cppScopes=new Set(['CompoundStatement','ForStatement','ForRangeLoop','LambdaExpression','FieldDeclarationList'])
const pyScopes=new Set(['FunctionDefinition','ClassDefinition','LambdaExpression'])

function inLiteral(tree:Tree,pos:number) {
  for(let node:SyntaxNode|null=tree.resolveInner(pos,-1);node;node=node.parent){
    if(/Comment|String|CharLiteral/i.test(node.name))return true
  }
  return false
}

// Keep user text literal, including dollar signs, braces and backslashes.
// CodeMirror's template syntax is reserved for the built-in snippets.
function insertSnippet(view:EditorView,body:string,from:number,to:number,option?:Completion) {
  const {state}=view
  const indent=/^[ \t]*/.exec(state.doc.lineAt(from).text)![0]
  const text=body.replace(/\n(?=[^\n])/g,'\n'+indent)
  const annotations=[isolateHistory.of('full')]
  view.dispatch({
    ...insertCompletionText(state,text,from,to),
    annotations:option?[...annotations,pickedCompletion.of(option)]:annotations,
  })
}

export function personalCompletions(snippets:Snippet[],descriptions:boolean) {
  // Prefer the longer match when both "read" and "quick read" exist.
  const ordered=[...snippets].sort((a,b)=>b.trigger.length-a.trigger.length)
  const wordChar=/[\p{L}\p{M}\p{N}_]/u
  const exact=(state:EditorState)=>{
    const {head,empty}=state.selection.main
    if(state.readOnly||!empty||!ordered.length)return
    const line=state.doc.lineAt(head)
    const before=line.text.slice(0,head-line.from)
    const match=ordered.find(({trigger})=>{
      if(!before.endsWith(trigger))return false
      const prev=before.at(-trigger.length-1)
      return !prev||!wordChar.test(prev)||!wordChar.test(trigger[0])
    })
    if(match&&!inLiteral(syntaxTree(state),head))return match
  }
  const option=({trigger,body}:Snippet):Completion=>({
    label:trigger,type:'snippet',detail:'Snippet của tôi',boost:20,
    info:descriptions?()=> {
      const preview=document.createElement('pre')
      preview.className='sn-preview'
      preview.textContent=body.slice(0,400)+(body.length>400?'…':'')
      return preview
    }:undefined,
    apply:(view,item,from,to)=>insertSnippet(view,body,from,to,item),
  })
  const source:CompletionSource=context=>{
    const {state,pos,explicit}=context
    if(state.readOnly||!state.selection.main.empty)return null
    const match=exact(state)
    if(match)return {
      from:pos-match.trigger.length,options:[option(match)],filter:false,
      getMatch:()=>[0,match.trigger.length],
    }
    const prefix=context.matchBefore(/[\p{L}\p{M}\p{N}_]+$/u)?.text??''
    if(!explicit&&prefix.length<2)return null
    const matches=ordered.filter(item=>item.trigger.startsWith(prefix))
    if(!matches.length||inLiteral(syntaxTree(state),pos))return null
    return {from:pos-prefix.length,options:matches.map(option)}
  }
  // A fast Enter can arrive during the autocomplete debounce, before a menu exists.
  function acceptPending(view:EditorView) {
    if(completionStatus(view.state)!=='pending'||view.composing)return false
    const match=exact(view.state)
    if(!match)return false
    const pos=view.state.selection.main.head
    insertSnippet(view,match.body,pos-match.trigger.length,pos)
    return true
  }
  return {source,acceptPending}
}

// Only follow a declarator, never an identifier in its initializer or arguments.
function declarator(node:SyntaxNode):SyntaxNode|null {
  let current:SyntaxNode|null=node
  while(current&&current.name.endsWith('Declarator'))current=current.firstChild
  return current?.name==='Identifier'?current:null
}

function pythonType(value:string) {
  if(/^\[|^list\s*\(|\.split\s*\(/.test(value))return 'list'
  if(/^["']|^(input|str)\s*\(/.test(value))return 'str'
  if(/^dict\s*\(|^\{\s*\}|^\{[^}]*:/.test(value))return 'dict'
  if(/^set\s*\(|^\{/.test(value))return 'set'
}

// Scan the existing incremental tree only when a completion is requested.
// Inner declarations replace outer ones. Skip bodies outside the current scope.
function visibleSymbols(context:CompletionContext,tree:Tree,cpp:boolean) {
  const {state,pos}=context
  const symbols=new Map<string,SymbolInfo>()
  const text=(n:SyntaxNode)=>state.sliceDoc(n.from,Math.min(n.to,n.from+140))
  function add(node:SyntaxNode|null,type:string,detail?:string,receiver?:string){
    if(!node||node.to>=pos)return
    const label=text(node)
    symbols.set(label,{option:{label,type,detail,boost:8},receiver})
  }
  tree.iterate({to:pos,enter(ref){
    if(ref.from>=pos)return false
    const kind=ref.name
    if(cpp){
      if(cppScopes.has(kind)&&ref.to<pos)return false
      if(kind==='StructSpecifier'||kind==='ClassSpecifier')add(ref.node.getChild('TypeIdentifier'),'type')
      if(kind==='FunctionDeclarator'){
        const node=ref.node
        const params=node.getChild('ParameterList')
        add(declarator(node),'function',params?text(params):'()')
        if((node.parent?.to??0)<pos)return false
      }
      if(kind==='Declaration'||kind==='ParameterDeclaration'||kind==='ForRangeLoop'){
        const node=ref.node
        let detail=''
        for(let item=node.firstChild;item;item=item.nextSibling){
          if(kind==='ForRangeLoop'&&item.name===')')break
          const id=declarator(item)
          if(!id)continue
          // Multiple declarators share a type, which may itself contain commas.
          if(!detail)detail=state.sliceDoc(node.from,Math.min(node.from+140,item.from))
            .replace(/^for\s*\(/,'').replace(/^(?:(?:const|static|constexpr)\s+)+/,'').trim()
          const inferred=detail==='auto'?text(item).split('=').at(-1)?.trim():detail
          const receiver=/^(?:std::)?(\w+)/.exec(inferred??'')?.[1]
          const params=item.getChild('ParameterList')
          // Lezer may parse vector<int> a(n) as a function prototype.
          if(params&&(!receiver||!Object.hasOwn(cppMembers,receiver)))add(id,'function',text(params))
          else add(id,'variable',detail,receiver)
          if(kind==='ForRangeLoop')break
        }
        if(kind!=='ForRangeLoop')return false
      }
    }else{
      if(pyScopes.has(kind)){
        const node=ref.node
        const params=node.getChild('ParamList')
        add(node.getChild('VariableName'),kind==='ClassDefinition'?'class':'function',params?text(params):undefined)
        if(ref.to<pos)return false
      }
      if(kind==='AssignStatement'||kind==='ParamList'){
        for(let part=ref.node.firstChild;part;part=part.nextSibling){
          if(kind==='AssignStatement'&&part.name==='AssignOp')break
          if(part.name!=='VariableName'||part.prevSibling?.name==='AssignOp')continue
          const next=part.nextSibling
          const annotation=next?.name==='TypeDef'?text(next).match(/:\s*(\w+)/)?.[1]?.toLowerCase():undefined
          const value=next?.name==='AssignOp'?next.nextSibling:null
          const receiver=annotation||(value?pythonType(text(value)):undefined)
          add(part,'variable',receiver,receiver)
        }
        return false
      }
      if(kind==='ImportStatement'){
        const node=ref.node
        if(node.firstChild?.name==='import'){
          for(let part:SyntaxNode|null=node.firstChild;part;part=part.nextSibling){
            if(part.name!=='VariableName'||part.prevSibling?.name==='as')continue
            const alias=part.nextSibling?.name==='as'?part.nextSibling.nextSibling:part
            add(alias,'namespace',text(part),text(part))
          }
        }
        return false
      }
    }
  }})
  return symbols
}

export function completionSource(language:Language, descriptions:boolean):CompletionSource {
  const cpp=language==='CPP17'
  return async context=>{
    const {state,pos,explicit}=context
    if(state.readOnly||!state.selection.main.empty)return null
    const word=context.matchBefore(identifier)
    const from=word?.from??pos
    const before=state.sliceDoc(Math.max(0,from-128),from)
    const member=/([\p{L}_][\p{L}\p{N}_]*)\s*(::|->|\.)$/u.exec(before)
    if(!member&&!explicit&&(word?.text.length??0)<2)return null
    // A newly opened file may still be parsing when the user jumps to its end.
    // Yield between small chunks instead of looking for symbols in a truncated tree.
    let parsed=ensureSyntaxTree(state,pos,15)
    for(let retry=0;!parsed&&retry<10;retry++){
      await new Promise(resolve=>setTimeout(resolve,0))
      if(context.aborted)return null
      parsed=ensureSyntaxTree(state,pos,15)
    }
    const tree=parsed??syntaxTree(state)
    if(inLiteral(tree,pos))return null
    const options=new Map<string,Completion>()
    const put=(items:readonly Completion[])=>{
      for(const item of items)options.set(item.label,item)
    }
    if(language!=='CPP17'&&language!=='PY3'){
      put(extraOptions(language,context,tree,from,member))
    }else if(member){
      const [,name,op]=member
      if(cpp&&op==='::'&&name==='std')put(std)
      else if(op==='.'||(cpp&&op==='->')){
        const members=cpp?cppMembers:pyMembers
        const symbol=visibleSymbols(context,tree,cpp).get(name)
        const receiver=symbol?symbol.receiver:name
        if(receiver&&Object.hasOwn(members,receiver))put(members[receiver])
      }
    }else if(!/(?:\.|::|->)$/.test(before)){
      if(!cpp){
        const builtins=await globalCompletion(context)
        put(builtins?.options??[])
        put(pyOptions)
        put(localCompletionSource(context)?.options??[])
      }else put(cppOptions)
      for(const {option} of visibleSymbols(context,tree,cpp).values())options.set(option.label,option)
    }
    if(!options.size)return null
    const hasParen=state.sliceDoc(pos,pos+1)==='('
    const results=Array.from(options.values(),item=>{
      const keepName=hasParen&&item.type==='function'
      if(!keepName&&descriptions)return item
      return {...item,info:descriptions?item.info:undefined,apply:keepName?undefined:item.apply}
    })
    return {from,options:results,validFor}
  }
}
