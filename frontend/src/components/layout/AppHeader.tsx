
import { useState } from 'react'
import {
  Bell,
  Search,
  ChevronDown,
  LogOut,
  UserRound,
  Settings,
} from 'lucide-react'
import { useLocation, useNavigate } from 'react-router-dom'

import { useAuth } from '../../context/AuthContext'

const pageTitles: Record<string, string> = {
  '/app': 'Overview',
  '/app/pipelines': 'Pipelines',
  '/app/datasets': 'Datasets',
  '/app/executions': 'Executions',
  '/app/intelligence': 'AI Insights',
  '/app/settings': 'Settings',
}

function getInitials(name: string) {
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part.charAt(0).toUpperCase())
    .join('')
}

export default function AppHeader() {
  const location = useLocation()
  const navigate = useNavigate()
  const { user, logout } = useAuth()

  const [accountMenuOpen, setAccountMenuOpen] = useState(false)
  const [isSigningOut, setIsSigningOut] = useState(false)

  const title = pageTitles[location.pathname] ?? 'Workspace'
  const fullName = user?.full_name ?? 'DataPulse User'
  const email = user?.email ?? ''
  const initials = getInitials(fullName) || 'DP'

  const handleSignOut = async () => {
    if (isSigningOut) return

    setIsSigningOut(true)

    try {
      await logout()
    } catch {
      // The local session is cleared by AuthContext even if the
      // server-side logout request fails.
    } finally {
      navigate('/login', { replace: true })
    }
  }

  return (
    <header className="sticky top-0 z-30 flex h-[76px] shrink-0 items-center justify-between border-b border-white/[0.07] bg-[#0B0B19]/90 px-6 backdrop-blur-xl xl:px-8">
      <div className="min-w-0">
        <p className="text-[10px] font-medium uppercase tracking-[0.16em] text-[#77758F]">
          Workspace
        </p>
        <h1 className="mt-0.5 text-lg font-semibold tracking-tight text-white">
          {title}
        </h1>
      </div>

      <div className="flex shrink-0 items-center gap-3 xl:gap-4">
        <div className="flex h-10 w-[200px] items-center gap-2 rounded-xl border border-white/[0.08] bg-white/[0.025] px-3 xl:w-[240px]">
          <Search size={16} className="shrink-0 text-[#77758F]" />
          <input
            type="search"
            placeholder="Search anything..."
            className="w-full min-w-0 bg-transparent text-xs text-white outline-none placeholder:text-[#77758F]"
          />
          <span className="rounded border border-white/10 px-1.5 py-0.5 font-mono text-[9px] text-[#77758F]">
            /
          </span>
        </div>

        <button
          type="button"
          aria-label="Notifications"
          className="relative rounded-xl border border-white/[0.08] p-2.5 text-[#9290A9] transition hover:bg-white/[0.05] hover:text-white"
        >
          <Bell size={17} />
          <span className="absolute right-2 top-2 h-1.5 w-1.5 rounded-full bg-violet-400" />
        </button>

        <div className="relative border-l border-white/[0.08] pl-3 xl:pl-4">
          <button
            type="button"
            onClick={() => setAccountMenuOpen((open) => !open)}
            aria-expanded={accountMenuOpen}
            aria-label="Open account menu"
            className="flex items-center gap-2 rounded-xl p-1.5 transition hover:bg-white/[0.05]"
          >
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-violet-400/20 bg-violet-500/15 text-xs font-semibold text-violet-300">
              {initials}
            </div>

            <div className="hidden text-left xl:block">
              <p className="max-w-[150px] truncate text-xs font-medium text-white">
                {fullName}
              </p>
              <p className="max-w-[150px] truncate text-[10px] text-[#77758F]">
                {email}
              </p>
            </div>

            <ChevronDown
              size={14}
              className={`text-[#77758F] transition-transform ${
                accountMenuOpen ? 'rotate-180' : ''
              }`}
            />
          </button>

          {accountMenuOpen && (
            <>
              <button
                type="button"
                aria-label="Close account menu"
                className="fixed inset-0 z-40 cursor-default"
                onClick={() => setAccountMenuOpen(false)}
              />

              <div className="absolute right-0 top-[calc(100%+14px)] z-50 w-64 overflow-hidden rounded-2xl border border-violet-300/15 bg-[#141326] shadow-[0_20px_60px_rgba(0,0,0,0.55)]">
                <div className="border-b border-white/[0.07] p-4">
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-violet-400/20 bg-violet-500/15 text-sm font-semibold text-violet-300">
                      {initials}
                    </div>
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-white">
                        {fullName}
                      </p>
                      <p className="truncate text-[11px] text-[#85829E]">
                        {email}
                      </p>
                    </div>
                  </div>
                </div>

                <div className="p-2">
                  <button
                    type="button"
                    onClick={() => setAccountMenuOpen(false)}
                    className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-xs text-[#C4C0D8] transition hover:bg-white/[0.05] hover:text-white"
                  >
                    <UserRound size={16} />
                    Account
                  </button>

                  <button
                    type="button"
                    onClick={() => {
                      setAccountMenuOpen(false)
                      navigate('/app/settings')
                    }}
                    className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-xs text-[#C4C0D8] transition hover:bg-white/[0.05] hover:text-white"
                  >
                    <Settings size={16} />
                    Settings
                  </button>

                  <div className="my-2 border-t border-white/[0.07]" />

                  <button
                    type="button"
                    onClick={handleSignOut}
                    disabled={isSigningOut}
                    className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-xs font-semibold text-rose-300 transition hover:bg-rose-400/10 disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    <LogOut size={16} />
                    {isSigningOut ? 'Signing out...' : 'Sign out'}
                  </button>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </header>
  )
}
