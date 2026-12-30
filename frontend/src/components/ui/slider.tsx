import type { ComponentProps } from 'react'
import { Slider as SliderPrimitive } from 'radix-ui'
import { cn } from '@/lib/utils'

type SliderProps = Omit<ComponentProps<typeof SliderPrimitive.Root>, 'children' | 'orientation' | 'value' | 'defaultValue'> & {
  value: [number]
  'aria-label': string
}

// KTDOJ has a single handle, labelled on the focusable thumb.
export function Slider({className, 'aria-label':label, 'aria-valuetext':text, ...props}:SliderProps) {
  return <SliderPrimitive.Root data-slot="slider" className={cn(
    'tw:relative tw:flex tw:h-7 tw:touch-none tw:items-center tw:select-none tw:data-disabled:opacity-50',
    className
  )} {...props}>
    <SliderPrimitive.Track data-slot="slider-track" className="tw:relative tw:h-1.5 tw:grow tw:overflow-hidden tw:rounded-full tw:bg-secondary">
      <SliderPrimitive.Range data-slot="slider-range" className="tw:absolute tw:h-full tw:bg-primary"/>
    </SliderPrimitive.Track>
    <SliderPrimitive.Thumb data-slot="slider-thumb" aria-label={label} aria-valuetext={text}
      className="tw:block tw:size-4 tw:rounded-full tw:border-2 tw:border-primary tw:bg-background tw:shadow-sm tw:focus-visible:ring-[3px] tw:focus-visible:ring-ring/50"/>
  </SliderPrimitive.Root>
}
