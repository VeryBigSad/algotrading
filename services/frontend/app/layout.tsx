import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Algotrading Platform',
  description: 'Midfreq trading platform for Moscow Exchange futures',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
