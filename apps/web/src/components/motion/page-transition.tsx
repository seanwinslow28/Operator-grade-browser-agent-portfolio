"use client"

import { usePathname } from "next/navigation"
import { AnimatePresence, motion, MotionConfig } from "framer-motion"
import { useReducedMotion } from "framer-motion"

const variants = {
  initial: { opacity: 0, y: 8 },
  animate: { opacity: 1, y: 0 },
  exit: { opacity: 0, y: -8 },
}

export function PageTransition({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()
  const shouldReduceMotion = useReducedMotion()

  if (shouldReduceMotion) {
    return <>{children}</>
  }

  return (
    <MotionConfig transition={{ duration: 0.25, ease: "easeInOut" }}>
      <AnimatePresence mode="wait">
        <motion.div
          key={pathname}
          initial="initial"
          animate="animate"
          exit="exit"
          variants={variants}
        >
          {children}
        </motion.div>
      </AnimatePresence>
    </MotionConfig>
  )
}
