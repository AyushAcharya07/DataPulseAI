
import { NavLink } from 'react-router-dom'
import {
  Activity,
  BrainCircuit,
  Database,
  LayoutDashboard,
  Settings,
  Workflow,
  PanelLeftClose,
} from 'lucide-react'
import Logo from '../ui/Logo'

const navigation = [
  {
    label: 'WORKSPACE',
    items: [
      { name: 'Overview', path: '/app', icon: LayoutDashboard, end: true },
      { name: 'Pipelines', path: '/app/pipelines', icon: Workflow },
      { name: 'Datasets', path: '/app/datasets', icon: Database },
      { name: 'Executions', path: '/app/executions', icon: Activity },
    ],
  },
  {
    label: 'INTELLIGENCE',
    items: [
      { name: 'AI Insights', path: '/app/intelligence', icon: BrainCircuit },
    ],
  },
  {
    label: 'PREFERENCES',
    items: [
      { name: 'Settings', path: '/app/settings', icon: Settings },
    ],
  },
]

export default function AppSidebar() {
  return (
    <aside className="flex h-full w-full flex-col overflow-hidden border-r border-white/[0.07] bg-[#0B0B19]">
      {/* Brand header */}
      <div className="flex h-[76px] shrink-0 items-center justify-between border-b border-white/[0.07] px-6">
        <Logo iconSize={36} />

        <button
          type="button"
          aria-label="Sidebar"
          className="rounded-lg p-2 text-[#77758F] transition hover:bg-white/[0.06] hover:text-white"
        >
          <PanelLeftClose size={17} />
        </button>
      </div>

      {/* Navigation scrolls only if it exceeds available height */}
      <div className="min-h-0 flex-1 space-y-8 overflow-y-auto px-4 py-7">
        {navigation.map((section) => (
          <div key={section.label}>
            <p className="mb-3 px-3 text-[10px] font-semibold tracking-[0.16em] text-[#686780]">
              {section.label}
            </p>

            <nav className="space-y-1">
              {section.items.map((item) => {
                const Icon = item.icon

                return (
                  <NavLink
                    key={item.path}
                    to={item.path}
                    end={'end' in item ? item.end : false}
                    className={({ isActive }) =>
                      `group flex items-center gap-3 rounded-xl px-3 py-2.5 text-[13px] font-medium transition-all ${
                        isActive
                          ? 'border border-violet-400/15 bg-violet-500/10 text-violet-300 shadow-[0_0_24px_rgba(139,92,246,0.06)]'
                          : 'border border-transparent text-[#9290A9] hover:bg-white/[0.045] hover:text-white'
                      }`
                    }
                  >
                    <Icon size={17} strokeWidth={1.8} />
                    <span>{item.name}</span>
                  </NavLink>
                )
              })}
            </nav>
          </div>
        ))}
      </div>

      {/* Workspace footer remains pinned */}
      <div className="shrink-0 border-t border-white/[0.07] p-4">
        <div className="flex items-center gap-3 rounded-xl bg-white/[0.035] p-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-violet-500/15 text-xs font-semibold text-violet-300">
            DP
          </div>

          <div className="min-w-0">
            <p className="truncate text-xs font-semibold text-white">
              DataPulse Workspace
            </p>
            <p className="mt-0.5 text-[10px] text-[#77758F]">
              Local environment
            </p>
          </div>
        </div>
      </div>
    </aside>
  )
}
