import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import React from "react"

interface MagicButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  children: React.ReactNode
  variant?: "primary" | "secondary"
  size?: "sm" | "md" | "lg"
}

export const MagicButton = React.forwardRef<HTMLButtonElement, MagicButtonProps>(
  ({ children, className, variant = "primary", size = "md", ...props }, ref) => {
    const sizeClasses = {
      sm: "px-3 py-1.5 text-sm",
      md: "px-4 py-2 text-base",
      lg: "px-6 py-3 text-lg",
    }

    const variantClasses = {
      primary: "bg-primary text-primary-foreground hover:bg-primary/90",
      secondary: "bg-secondary text-secondary-foreground hover:bg-secondary/80",
    }

    return (
      <button
        ref={ref}
        className={cn(
          "rounded-full font-medium transition-colors",
          sizeClasses[size],
          variantClasses[variant],
          className
        )}
        {...props}
      >
        {children}
      </button>
    )
  }
)
MagicButton.displayName = "MagicButton"
