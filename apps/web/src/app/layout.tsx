import type { Metadata } from "next"
import { Inter } from "next/font/google"
import "./globals.css"
import { Navigation } from "@/components/navigation"
import Providers from "./providers"
import { ThemeProvider } from "@/components/theme/theme-provider"
import { ThemeToggle } from "@/components/theme/theme-toggle"
import { PageTransition } from "@/components/motion/page-transition"
import { Toaster } from "sonner"

const inter = Inter({ subsets: ["latin"] })

export const metadata: Metadata = {
  title: "Operator Browser Agent",
  description: "Production-grade browser automation with enterprise safety",
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en" className="h-full" suppressHydrationWarning>
      <body className={`${inter.className} h-full`}>
        <ThemeProvider>
          <Providers>
          <div className="flex h-full">
            {/* Sidebar */}
            <aside className="w-64 border-r bg-card">
              <div className="p-6">
                <h1 className="text-xl font-bold">Operator Agent</h1>
                <p className="text-sm text-muted-foreground mt-1">Browser Automation</p>
              </div>
              <Navigation />
            </aside>

            {/* Main Content */}
            <main className="flex-1 overflow-auto">
              <div className="absolute top-4 right-4 z-50">
                <ThemeToggle />
              </div>
              <PageTransition>
                <div className="container py-6">
                  {children}
                </div>
              </PageTransition>
            </main>
          </div>
          <Toaster position="bottom-right" />
          </Providers>
        </ThemeProvider>
      </body>
    </html>
  )
}
