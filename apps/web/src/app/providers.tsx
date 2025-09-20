"use client"

import { QueryClientProvider } from "@tanstack/react-query"
import { queryClient } from "@/lib/api"
// Remove devtools for now - optional dependency
import { Toaster } from "sonner"

export default function Providers({ children }: { children: React.ReactNode }) {
  return (
    <QueryClientProvider client={queryClient}>
      {children}
      <Toaster richColors position="bottom-right" />
    </QueryClientProvider>
  )
}
