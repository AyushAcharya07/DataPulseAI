
import { Bell, Search, ChevronDown } from 'lucide-react'
import { useLocation } from 'react-router-dom'

const pageTitles: Record<string, string> = {
  '/app': 'Overview',
  '/app/pipelines': 'Pipelines',
  '/app/datasets': 'Datasets',
  '/app/executions': 'Executions',
  '/app/intelligence': 'AI Insights',
  '/app/settings': 'Settings',
}

export default function AppHeader() {
  const location = useLocation()
  const title = pageTitles[location.pathname] ?? 'Workspace'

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

        <div className="flex items-center gap-2 border-l border-white/[0.08] pl-3 xl:pl-4">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-violet-400/20 bg-violet-500/15 text-xs font-semibold text-violet-300">
            AY
          </div>

          <div className="hidden xl:block">
            <p className="text-xs font-medium text-white">Workspace User</p>
            <p className="text-[10px] text-[#77758F]">Administrator</p>
          </div>

          <ChevronDown size={14} className="text-[#77758F]" />
        </div>
      </div>
    </header>
  )
}
