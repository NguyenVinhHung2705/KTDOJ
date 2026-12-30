import * as React from "react"
import { cn } from "@/lib/utils"
import { Progress as ProgressPrimitive } from "radix-ui"

function Progress({
  className,
  value,
  max = 100,
  ...props
}: React.ComponentProps<typeof ProgressPrimitive.Root>) {
  const total = Number.isFinite(max) && max > 0 ? max : 100
  const current = value == null || !Number.isFinite(value) ? null : Math.max(0, Math.min(value, total))
  const percent = 100 * (current ?? 0) / total
  return (
    <ProgressPrimitive.Root
      data-slot="progress"
      max={total}
      value={current}
      className={cn(
        "tw:relative tw:h-2 tw:w-full tw:overflow-hidden tw:rounded-full tw:bg-muted",
        className
      )}
      {...props}
    >
      <ProgressPrimitive.Indicator
        data-slot="progress-indicator"
        className="tw:h-full tw:w-full tw:flex-1 tw:bg-primary tw:motion-safe:transition-transform"
        style={{ transform: `translateX(-${100 - percent}%)` }}
      />
    </ProgressPrimitive.Root>
  )
}

export { Progress }
