"use client"

import { MotionConfig } from "motion/react"
import { ThemeProvider } from "next-themes"

import { Traductions } from "@/components/app/traductions"
import { Toaster } from "@/components/ui/sonner"
import { TooltipProvider } from "@/components/ui/tooltip"
import type { Langue } from "@/lib/i18n/langues"

export function Fournisseurs({ langue, children }: { langue: Langue; children: React.ReactNode }) {
  return (
    <Traductions langue={langue}>
    {/* Sombre par defaut, quel que soit le systeme ; le choix clair/sombre de chacun est garde (localStorage). */}
    <ThemeProvider attribute="class" defaultTheme="dark" enableSystem={false} disableTransitionOnChange>
      {/* Les animations suivent le reglage « reduire les animations » du systeme. */}
      <MotionConfig reducedMotion="user">
        <TooltipProvider delay={300}>
          {children}
          <Toaster position="bottom-center" mobileOffset={{ bottom: 88 }} />
        </TooltipProvider>
      </MotionConfig>
    </ThemeProvider>
    </Traductions>
  )
}
