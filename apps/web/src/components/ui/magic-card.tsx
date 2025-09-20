import { cn } from "@/lib/utils"

interface MagicCardProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode
}

export function MagicCard({ children, className, ...props }: MagicCardProps) {
  return (
    <div
      className={cn(
        "rounded-lg border bg-card p-6 shadow-card transition-shadow hover:shadow-cardHover",
        className
      )}
      {...props}
    >
      {children}
    </div>
  )
}
