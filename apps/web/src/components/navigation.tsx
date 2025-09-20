"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { cn } from "@/lib/utils"
import {
  Home,
  Shield,
  PlayCircle,
  FileText,
  Package,
  Activity,
  CheckCircle2
} from "lucide-react"

const navItems = [
  { href: "/", label: "Dashboard", icon: Home },
  { href: "/approvals", label: "Approvals", icon: CheckCircle2 },
  { href: "/runs", label: "Runs", icon: PlayCircle },
  { href: "/policies", label: "Policies", icon: Shield },
  { href: "/portfolio", label: "Portfolio", icon: Package },
  { href: "/system", label: "System", icon: Activity },
]

export function Navigation() {
  const pathname = usePathname()

  return (
    <nav className="flex flex-col gap-2 p-4">
      {navItems.map((item) => {
        const Icon = item.icon
        const isActive = pathname === item.href ||
          (item.href !== "/" && pathname.startsWith(item.href))

        return (
          <Link
            key={item.href}
            href={item.href}
            className={cn(
              "flex items-center gap-3 px-3 py-2 rounded-lg transition-colors",
              "hover:bg-accent hover:text-accent-foreground",
              isActive && "bg-accent text-accent-foreground font-medium"
            )}
          >
            <Icon className="h-4 w-4" />
            <span>{item.label}</span>
          </Link>
        )
      })}
    </nav>
  )
}
