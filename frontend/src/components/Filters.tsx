import { useState, useSyncExternalStore, type ReactNode, type ReactElement } from 'react'
import { Check, ChevronsUpDown } from 'lucide-react'
import { Sheet, SheetContent, SheetTitle, SheetTrigger } from './ui/sheet'
import { Popover, PopoverContent, PopoverTrigger } from './ui/popover'
import { Command, CommandInput, CommandList, CommandItem, CommandEmpty } from './ui/command'
import { Button } from './ui/button'

const narrow=matchMedia('(max-width:900px)')
function subscribe(fn:()=>void) {
  narrow.addEventListener('change',fn)
  return ()=>narrow.removeEventListener('change',fn)
}
const useNarrow=()=>useSyncExternalStore(subscribe,()=>narrow.matches)
type Panel={open:boolean;toggle:(open:boolean)=>void;children:ReactNode}

export function MobileFilters({open,toggle,children}:Panel) {
  if(!useNarrow())return children
  return <Sheet open={open} onOpenChange={toggle}>
    <SheetContent aria-describedby={undefined} className="filter-panel"><SheetTitle>Bộ lọc bài nộp</SheetTitle>
      {children}
    </SheetContent>
  </Sheet>
}

export function FilterPanel({open,toggle,trigger,children}:Panel&{trigger:ReactNode}) {
  const content=<>{children}<Button onClick={()=>toggle(false)}>Xong</Button></>
  return useNarrow()?<Sheet open={open} onOpenChange={toggle}>
    <SheetTrigger asChild>{trigger}</SheetTrigger>
    <SheetContent aria-describedby={undefined} className="filter-panel"><SheetTitle>Bộ lọc nâng cao</SheetTitle>{content}</SheetContent>
  </Sheet>:<Popover open={open} onOpenChange={toggle}>
    <PopoverTrigger asChild>{trigger}</PopoverTrigger>
    <PopoverContent align="end" className="filter-panel" aria-label="Bộ lọc nâng cao">{content}</PopoverContent>
  </Popover>
}

const fold=(s:string)=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replaceAll('đ','d')
export function TopicPicker({options,value,onChange}:{options:ReactElement<{value:string; children:ReactNode}>[];value:string;onChange:(v:string)=>void}) {
  const [open,setOpen]=useState(false)
  const choose=(name:string)=>{onChange(name);setOpen(false)}
  return <Popover open={open} onOpenChange={setOpen}>
    <PopoverTrigger asChild><Button variant="outline" role="combobox" className="topic-filter" aria-label="Chủ đề" aria-expanded={open}>
      <span>{value||'Chủ đề'}</span><ChevronsUpDown/>
    </Button></PopoverTrigger>
    <PopoverContent className="tw:p-0" align="start" aria-label="Chọn chủ đề">
      <Command filter={(name,q)=>Number(fold(name).includes(fold(q)))}>
        <CommandInput placeholder="Tìm chủ đề…"/>
        <CommandList>
          <CommandEmpty>Không có chủ đề phù hợp.</CommandEmpty>
          <CommandItem value="Tất cả chủ đề" onSelect={()=>choose('')}>Tất cả chủ đề{!value&&<Check/>}</CommandItem>
          {options.map(({props})=><CommandItem key={props.value} value={props.value} onSelect={()=>choose(props.value)}>
            {props.children}{value===props.value&&<Check/>}
          </CommandItem>)}
        </CommandList>
      </Command>
    </PopoverContent>
  </Popover>
}
