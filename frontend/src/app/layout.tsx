import type { Metadata, Viewport } from "next"

import { Frame } from "@/components/frame"
import "./globals.css"

export const metadata: Metadata = {
  title: "Lumera",
  description: "What Lumera Drinks can trust this week, what to do next, and the papers behind it.",
}

export const viewport: Viewport = {
  themeColor: "#000000",
  width: "device-width",
  initialScale: 1,
}

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full">
      <body className="min-h-full">
        <Frame>{children}</Frame>
      </body>
    </html>
  )
}
