
import { useState } from 'react'
import { ArrowUpRight, Menu, X } from 'lucide-react'
import Logo from '../ui/Logo'

const navigationLinks = [
  { label: 'Platform', href: '#platform' },
  { label: 'Features', href: '#features' },
  { label: 'How it works', href: '#how-it-works' },
]

export default function Navbar() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  return (
    <header className="sticky top-0 z-50 border-b border-white/[0.07] bg-[#080914]/85 backdrop-blur-xl">
      <nav
        className="mx-auto flex h-[76px] max-w-[1700px] items-center justify-between gap-5 px-6 sm:px-10 xl:px-12"
        aria-label="Main navigation"
      >
        {/* Brand and tagline */}
        <div className="flex min-w-0 shrink-0 items-center">
          <a href="#top" aria-label="DataPulse AI home">
            <Logo iconSize={38} />
          </a>

          <div className="mx-4 hidden h-7 w-px bg-white/20 sm:block" />

          <span className="hidden whitespace-nowrap text-[10px] font-medium tracking-[0.19em] text-[#AAA8C0] lg:block">
            DATA PIPELINE INTELLIGENCE
          </span>
        </div>

        {/* Desktop navigation */}
        <div className="hidden items-center gap-8 md:flex lg:gap-10">
          {navigationLinks.map((link) => (
            <a
              key={link.label}
              href={link.href}
              className="whitespace-nowrap text-[14px] font-medium text-[#D0CCDF] transition-colors hover:text-white"
            >
              {link.label}
            </a>
          ))}
        </div>

        {/* Desktop actions */}
        <div className="hidden shrink-0 items-center gap-6 md:flex">
          <a
            href="#sign-in"
            className="whitespace-nowrap text-[14px] font-medium text-[#D0CCDF] transition-colors hover:text-white"
          >
            Sign in
          </a>

          <a
            href="#get-started"
            className="group inline-flex items-center gap-2 whitespace-nowrap rounded-xl bg-gradient-to-r from-violet-500 to-violet-600 px-6 py-3 text-[14px] font-semibold text-white shadow-[0_5px_25px_rgba(124,58,237,0.3)] transition-all hover:-translate-y-0.5 hover:shadow-[0_8px_30px_rgba(124,58,237,0.45)]"
          >
            Get started
            <ArrowUpRight
              size={16}
              className="transition-transform group-hover:-translate-y-0.5 group-hover:translate-x-0.5"
            />
          </a>
        </div>

        {/* Mobile menu button */}
        <button
          type="button"
          className="rounded-lg border border-white/10 p-2 text-white md:hidden"
          onClick={() => setMobileMenuOpen((open) => !open)}
          aria-label={mobileMenuOpen ? 'Close menu' : 'Open menu'}
          aria-expanded={mobileMenuOpen}
        >
          {mobileMenuOpen ? <X size={21} /> : <Menu size={21} />}
        </button>
      </nav>

      {/* Mobile navigation */}
      {mobileMenuOpen && (
        <div className="border-t border-white/[0.06] bg-[#101120]/95 px-6 py-5 backdrop-blur-xl md:hidden">
          <div className="flex flex-col gap-5">
            {navigationLinks.map((link) => (
              <a
                key={link.label}
                href={link.href}
                onClick={() => setMobileMenuOpen(false)}
                className="text-sm font-medium text-[#C5C2D8] transition-colors hover:text-white"
              >
                {link.label}
              </a>
            ))}

            <div className="flex items-center gap-5 border-t border-white/10 pt-5">
              <a
                href="#sign-in"
                onClick={() => setMobileMenuOpen(false)}
                className="text-sm text-[#C5C2D8]"
              >
                Sign in
              </a>

              <a
                href="#get-started"
                onClick={() => setMobileMenuOpen(false)}
                className="inline-flex items-center gap-2 rounded-lg bg-violet-600 px-4 py-2.5 text-sm font-semibold text-white"
              >
                Get started
                <ArrowUpRight size={15} />
              </a>
            </div>
          </div>
        </div>
      )}
    </header>
  )
}
