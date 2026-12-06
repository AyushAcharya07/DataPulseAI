import { useMemo, useState } from 'react'
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BrainCircuit,
  CalendarDays,
  CheckCircle2,
  CircleDot,
  Clock3,
  Database,
  Download,
  Gauge,
  Layers3,
  MoreHorizontal,
  Play,
  Plus,
  Search,
  Sparkles,
  TrendingUp,
  Workflow,
  Zap,
} from 'lucide-react'

const metrics = [
  { label: 'Total pipelines', value: '24', detail: 'Registered pipelines', icon: Layers3, tone: 'violet' },
  { label: 'Successful runs', value: '1,284', detail: '+12.8% vs last week', icon: Play, tone: 'green' },
  { label: 'Failed runs', value: '12', detail: 'Across 3 pipelines', icon: AlertTriangle, tone: 'rose' },
  { label: 'Success rate', value: '98.7%', detail: '+2.4% vs last week', icon: TrendingUp, tone: 'cyan' },
] as const

const pipelines = [
  { name: 'Customer ETL', schedule: 'Daily', lastRun: '10 min ago', status: 'Success', icon: Database },
  { name: 'Sales Analytics ETL', schedule: 'Hourly', lastRun: '28 min ago', status: 'Success', icon: TrendingUp },
  { name: 'Inventory Pipeline', schedule: 'Daily', lastRun: '1 hr ago', status: 'Running', icon: Layers3 },
  { name: 'Product Master ETL', schedule: 'Daily', lastRun: '3 hrs ago', status: 'Success', icon: Workflow },
  { name: 'Finance Pipeline', schedule: 'Daily', lastRun: '5 hrs ago', status: 'Failed', icon: Gauge },
]

const timeline = [
  { day: 'Oct 26', value: 44 },
  { day: 'Oct 27', value: 62 },
  { day: 'Oct 28', value: 49 },
  { day: 'Oct 29', value: 70 },
  { day: 'Oct 30', value: 78 },
  { day: 'Oct 31', value: 100 },
  { day: 'Nov 01', value: 76 },
]

const logs = [
  { time: '09:02:11', level: 'INFO', message: 'Starting pipeline: Customer ETL (v2.4.1)' },
  { time: '09:02:14', level: 'INFO', message: 'Connecting to source: PostgreSQL (customer_db)' },
  { time: '09:02:37', level: 'INFO', message: 'Extracted 1,248,370 records (duration: 23s)' },
  { time: '09:03:02', level: 'INFO', message: 'Applying transformations (PySpark)...' },
  { time: '09:04:18', level: 'INFO', message: 'Transformed records: 1,248,370' },
  { time: '09:05:42', level: 'INFO', message: 'Loading to warehouse: analytics_dw.customer' },
  { time: '09:06:18', level: 'INFO', message: 'Load complete. 1,248,370 rows written.' },
  { time: '09:06:22', level: 'INFO', message: 'Pipeline completed successfully in 4m 26s.' },
]

const metricTone: Record<string, string> = {
  violet: 'bg-violet-500/15 text-violet-300 ring-violet-400/20',
  green: 'bg-emerald-500/15 text-emerald-300 ring-emerald-400/20',
  rose: 'bg-rose-500/15 text-rose-300 ring-rose-400/20',
  cyan: 'bg-cyan-500/15 text-cyan-300 ring-cyan-400/20',
}

const statusTone: Record<string, string> = {
  Success: 'border-emerald-400/20 bg-emerald-400/10 text-emerald-300',
  Running: 'border-violet-400/20 bg-violet-400/10 text-violet-300',
  Failed: 'border-rose-400/20 bg-rose-400/10 text-rose-300',
}

function Panel({
  children,
  className = '',
}: {
  children: React.ReactNode
  className?: string
}) {
  return (
    <section
      className={`rounded-2xl border border-violet-300/[0.13] bg-[#111122]/95 shadow-[0_16px_50px_rgba(0,0,0,0.22)] backdrop-blur-xl ${className}`}
    >
      {children}
    </section>
  )
}

function PanelHeading({
  icon: Icon,
  title,
  action,
}: {
  icon: React.ElementType
  title: string
  action?: React.ReactNode
}) {
  return (
    <div className="flex min-w-0 items-center justify-between gap-3">
      <div className="flex min-w-0 items-center gap-2.5">
        <Icon size={18} className="shrink-0 text-violet-300" />
        <h3 className="truncate text-sm font-semibold tracking-tight text-white">{title}</h3>
      </div>
      {action}
    </div>
  )
}

export default function OverviewPage() {
  const [logQuery, setLogQuery] = useState('')
  const [logLevel, setLogLevel] = useState('ALL')

  const filteredLogs = useMemo(
    () =>
      logs.filter((log) => {
        const matchesLevel = logLevel === 'ALL' || log.level === logLevel
        const searchable = `${log.time} ${log.level} ${log.message}`.toLowerCase()
        return matchesLevel && searchable.includes(logQuery.trim().toLowerCase())
      }),
    [logLevel, logQuery],
  )

  const downloadLogs = () => {
    const content = filteredLogs
      .map((log, index) => `${String(index + 1).padStart(3, '0')} [${log.time}] ${log.level} ${log.message}`)
      .join('\n')
    const blob = new Blob([content], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'datapulse-execution-logs.txt'
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="relative isolate min-h-full overflow-hidden px-6 py-7 xl:px-8 2xl:px-10">
      {/* The global AppBackground supplies the ambient purple lighting and wave artwork. */}
      <div className="pointer-events-none absolute -top-36 left-[35%] -z-10 h-[460px] w-[620px] rounded-full bg-violet-700/10 blur-[150px]" />

      <div className="relative z-10 mx-auto w-full max-w-[1900px]">
        <div className="mb-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-2 text-xs font-medium text-[#AAA6C2]">
            <span className="h-2 w-2 rounded-full bg-violet-400 shadow-[0_0_12px_rgba(167,139,250,0.8)]" />
            Workspace overview
          </div>
          <span className="rounded-full border border-amber-300/25 bg-amber-300/[0.07] px-3.5 py-1.5 text-[10px] font-bold tracking-[0.08em] text-amber-200">
            ILLUSTRATIVE DEMO DATA
          </span>
        </div>

        {/* Hero and KPI cards */}
        <section className="mb-8 grid grid-cols-1 items-center gap-8 2xl:grid-cols-[minmax(360px,0.8fr)_minmax(0,1.8fr)]">
          <div className="min-w-0">
            <p className="mb-2 text-base text-[#B8ADD5]">Good afternoon 👋</p>
            <h2 className="max-w-xl text-5xl font-bold leading-[0.98] tracking-[-0.06em] text-white xl:text-6xl 2xl:text-7xl">
              Pipeline
              <br />
              <span className="bg-gradient-to-r from-violet-300 via-fuchsia-400 to-indigo-400 bg-clip-text text-transparent">
                intelligence
              </span>
            </h2>
            <p className="mt-4 max-w-xl text-sm leading-7 text-[#B5B1C9] xl:text-base">
              Register, run, monitor and understand your data pipelines with intelligent insights.
            </p>
            <div className="mt-6 flex flex-wrap items-center gap-3">
              <button
                type="button"
                className="inline-flex min-h-12 items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-purple-500 px-6 py-3 text-sm font-semibold text-white shadow-[0_8px_30px_rgba(124,58,237,0.32)] transition hover:-translate-y-0.5 hover:brightness-110"
              >
                <Plus size={18} />
                Register pipeline
              </button>
              <button
                type="button"
                className="inline-flex min-h-12 items-center justify-center gap-2 rounded-xl border border-violet-300/25 bg-[#151429]/90 px-6 py-3 text-sm font-semibold text-white transition hover:border-violet-300/50 hover:bg-violet-500/10"
              >
                <Play size={17} />
                Run pipeline
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">
            {metrics.map((metric) => {
              const Icon = metric.icon
              return (
                <Panel
                  key={metric.label}
                  className="min-h-[154px] p-4 transition duration-300 hover:-translate-y-1 hover:border-violet-300/30 xl:p-5"
                >
                  <div className="flex items-center justify-between">
                    <div className={`flex h-11 w-11 items-center justify-center rounded-2xl ring-1 ${metricTone[metric.tone]}`}>
                      <Icon size={21} />
                    </div>
                    {metric.tone === 'green' && (
                      <span className="text-[10px] font-semibold text-emerald-300">LIVE*</span>
                    )}
                  </div>
                  <p className="mt-4 text-3xl font-bold tracking-tight text-white xl:text-4xl">{metric.value}</p>
                  <p className="mt-1 text-xs font-semibold text-[#D8D3E8]">{metric.label}</p>
                  <p className="mt-1.5 text-[10px] text-[#85829E]">{metric.detail}</p>
                </Panel>
              )
            })}
          </div>
        </section>

        {/* Three-column dashboard workspace */}
        <div className="grid grid-cols-1 items-start gap-5 2xl:grid-cols-[minmax(275px,0.82fr)_minmax(560px,1.65fr)_minmax(310px,0.95fr)]">
          {/* Pipeline registry preview */}
          <Panel className="p-4 xl:p-5">
            <PanelHeading
              icon={Layers3}
              title="Pipelines"
              action={
                <button type="button" className="flex shrink-0 items-center gap-1 text-xs font-medium text-violet-300 transition hover:text-white">
                  View all <ArrowRight size={14} />
                </button>
              }
            />
            <div className="mt-5 space-y-1">
              {pipelines.map((pipeline) => {
                const Icon = pipeline.icon
                return (
                  <div
                    key={pipeline.name}
                    className="group flex items-center gap-2.5 rounded-xl border border-transparent px-2 py-3.5 transition hover:border-violet-400/20 hover:bg-violet-500/[0.07]"
                  >
                    <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-violet-300/10 bg-violet-500/10 text-violet-300">
                      <Icon size={18} />
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-xs font-semibold text-white">{pipeline.name}</p>
                      <p className="mt-1 text-[10px] text-[#85829E]">
                        {pipeline.schedule} · {pipeline.lastRun}
                      </p>
                    </div>
                    <span className={`shrink-0 rounded-full border px-2 py-1 text-[9px] font-semibold ${statusTone[pipeline.status]}`}>
                      {pipeline.status}
                    </span>
                    <button
                      type="button"
                      aria-label={`More options for ${pipeline.name}`}
                      className="shrink-0 text-[#77758F] opacity-60 transition hover:text-white group-hover:opacity-100"
                    >
                      <MoreHorizontal size={16} />
                    </button>
                  </div>
                )
              })}
            </div>
            <div className="mt-4 border-t border-white/[0.07] pt-4">
              <button
                type="button"
                className="flex w-full items-center justify-center gap-2 rounded-xl border border-dashed border-violet-300/25 py-3.5 text-sm font-medium text-violet-300 transition hover:bg-violet-500/[0.07]"
              >
                <Plus size={16} /> Add a pipeline
              </button>
            </div>
          </Panel>

          {/* Main execution workspace */}
          <div className="min-w-0 space-y-5">
            <Panel className="overflow-hidden p-4 xl:p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <PanelHeading icon={Workflow} title="Customer ETL · Pipeline flow" />
                <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1.5 text-[10px] font-semibold text-emerald-300">
                  <CheckCircle2 size={13} /> Completed
                </span>
              </div>

              <div className="mt-6 grid grid-cols-4 items-stretch gap-2.5">
                {[
                  { title: 'Source', subtitle: 'PostgreSQL', icon: Database },
                  { title: 'Extract', subtitle: 'Python', icon: Workflow },
                  { title: 'Transform', subtitle: 'PySpark', icon: Sparkles },
                  { title: 'Load', subtitle: 'Warehouse', icon: Database },
                ].map((step, index) => {
                  const Icon = step.icon
                  return (
                    <div key={step.title} className="relative min-w-0">
                      <div className="relative flex min-h-[116px] flex-col items-center justify-center gap-2 rounded-xl border border-violet-300/20 bg-gradient-to-br from-violet-500/[0.14] to-[#17152B] px-2 py-4 text-center">
                        <Icon size={22} className="shrink-0 text-violet-300" />
                        <p className="text-xs font-semibold text-white">{step.title}</p>
                        <p className="text-[10px] text-[#A6A2C0]">{step.subtitle}</p>
                        <CheckCircle2 size={15} className="absolute -right-1.5 -top-1.5 rounded-full bg-[#101120] text-emerald-400" />
                      </div>
                      {index < 3 && (
                        <ArrowRight size={16} className="absolute -right-[15px] top-1/2 z-10 -translate-y-1/2 text-violet-400" />
                      )}
                    </div>
                  )
                })}
              </div>
              <div className="mt-4 flex justify-end">
                <button type="button" className="flex items-center gap-1 text-xs font-medium text-violet-300 transition hover:text-white">
                  View details <ArrowRight size={14} />
                </button>
              </div>
            </Panel>

            <Panel className="p-4 xl:p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <PanelHeading icon={CalendarDays} title="Execution timeline" />
                <button type="button" className="flex items-center gap-2 rounded-lg border border-white/10 bg-white/[0.025] px-3 py-2 text-[11px] text-[#C2BED5]">
                  Last 7 days <Clock3 size={13} />
                </button>
              </div>
              <div className="mt-6 flex h-[150px] items-end gap-3 border-b border-white/[0.07] px-2 xl:gap-5">
                {timeline.map((item) => (
                  <div key={item.day} className="flex h-full min-w-0 flex-1 flex-col items-center justify-end gap-2">
                    <div
                      className="w-full max-w-[54px] rounded-t-lg bg-gradient-to-t from-violet-700 via-violet-500 to-fuchsia-400 shadow-[0_0_22px_rgba(139,92,246,0.22)]"
                      style={{ height: `${item.value}%` }}
                    />
                    <span className="whitespace-nowrap text-[9px] text-[#85829E]">{item.day}</span>
                  </div>
                ))}
              </div>
              <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2 text-xs text-[#AAA8C0]">
                  <span className="h-2.5 w-2.5 rounded-full bg-emerald-400" /> Success <strong className="text-white">1,284</strong>
                </div>
                <div className="flex items-center gap-2 text-xs text-[#AAA8C0]">
                  <span className="h-2.5 w-2.5 rounded-full bg-rose-400" /> Failed <strong className="text-white">12</strong>
                </div>
                <div className="flex items-center gap-2 text-xs text-[#AAA8C0]">
                  <span className="h-2.5 w-2.5 rounded-full bg-violet-400" /> Running <strong className="text-white">3</strong>
                </div>
              </div>
            </Panel>

            {/* Larger, wider execution log viewer */}
            <Panel className="overflow-hidden p-4 xl:p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <PanelHeading icon={Activity} title="Execution logs · Customer ETL (Run #ETL-7842)" />
                <div className="flex items-center gap-2">
                  <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-400/20 bg-emerald-400/10 px-2.5 py-1.5 text-[10px] font-semibold text-emerald-300">
                    <CheckCircle2 size={12} /> Success
                  </span>
                  <span className="text-[10px] text-[#85829E]">4m 26s</span>
                </div>
              </div>

              <div className="mt-4 flex flex-wrap items-center gap-2 rounded-xl border border-white/[0.08] bg-[#0B0B18] px-3 py-2.5">
                <Search size={15} className="shrink-0 text-[#77758F]" />
                <input
                  type="search"
                  value={logQuery}
                  onChange={(event) => setLogQuery(event.target.value)}
                  placeholder="Search logs, timestamps or messages..."
                  aria-label="Search execution logs"
                  className="min-w-[180px] flex-1 bg-transparent text-xs text-white outline-none placeholder:text-[#77758F]"
                />
                <select
                  value={logLevel}
                  onChange={(event) => setLogLevel(event.target.value)}
                  aria-label="Filter logs by level"
                  className="rounded-lg border border-white/[0.08] bg-[#151429] px-3 py-2 text-[11px] text-[#C2BED5] outline-none focus:border-violet-400/40"
                >
                  <option value="ALL">All levels</option>
                  <option value="INFO">INFO</option>
                  <option value="WARN">WARN</option>
                  <option value="ERROR">ERROR</option>
                </select>
                <button
                  type="button"
                  onClick={downloadLogs}
                  aria-label="Download filtered execution logs"
                  title="Download filtered logs"
                  className="rounded-lg p-2 text-[#85829E] transition hover:bg-white/[0.06] hover:text-white"
                >
                  <Download size={16} />
                </button>
              </div>

              <div className="mt-3 h-[390px] overflow-auto rounded-xl border border-white/[0.04] bg-[#080914] p-4 xl:h-[460px] 2xl:h-[500px]">
                {filteredLogs.length > 0 ? (
                  <div className="min-w-[650px] space-y-1.5">
                    {filteredLogs.map((log, index) => (
                      <div
                        key={`${log.time}-${index}`}
                        className="grid grid-cols-[42px_92px_62px_minmax(0,1fr)] items-start gap-3 rounded-md px-2 py-2 font-mono text-[11px] leading-6 transition hover:bg-white/[0.035] xl:text-xs"
                      >
                        <span className="text-[#64627D]">{String(index + 1).padStart(3, '0')}</span>
                        <span className="whitespace-nowrap text-[#9290A9]">[{log.time}]</span>
                        <span className={`font-bold ${log.level === 'ERROR' ? 'text-rose-400' : log.level === 'WARN' ? 'text-amber-300' : 'text-emerald-400'}`}>
                          {log.level}
                        </span>
                        <span className="min-w-0 whitespace-normal break-words text-[#D0CCE0]">{log.message}</span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="flex h-full min-h-[220px] flex-col items-center justify-center gap-2 text-center">
                    <Search size={22} className="text-[#64627D]" />
                    <p className="text-sm font-medium text-[#C4C0D8]">No matching log entries</p>
                    <p className="text-xs text-[#77758F]">Try another search term or choose a different log level.</p>
                  </div>
                )}
              </div>

              <div className="mt-3 flex items-center justify-between gap-3 text-[10px] text-[#77758F]">
                <span>Illustrative execution output · {filteredLogs.length} entries</span>
                <span className="flex items-center gap-1.5 text-emerald-300">
                  <CircleDot size={11} /> Completed
                </span>
              </div>
            </Panel>
          </div>

          {/* AI intelligence */}
          <Panel className="relative overflow-hidden border-violet-400/20 p-4 shadow-[0_0_55px_rgba(124,58,237,0.10)] xl:p-5">
            <div className="pointer-events-none absolute -right-20 -top-20 h-56 w-56 rounded-full bg-violet-600/15 blur-[85px]" />
            <div className="relative">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <PanelHeading icon={BrainCircuit} title="AI intelligence" />
                <span className="rounded-full border border-violet-400/20 bg-violet-500/10 px-2.5 py-1 text-[9px] font-medium text-violet-300">
                  Planned capability
                </span>
              </div>
              <p className="mt-3 text-xs leading-6 text-[#AAA8C0]">
                Understand pipeline outcomes, uncover patterns and discover opportunities to improve your data operations.
              </p>

              <div className="mt-5 rounded-xl border border-emerald-400/15 bg-emerald-400/[0.045] p-3.5">
                <div className="flex items-center gap-2 text-[11px] font-semibold text-emerald-300">
                  <CheckCircle2 size={15} /> Successful run insight
                </div>
                <p className="mt-2 text-xs font-semibold text-white">Customer ETL · Processing summary</p>
                <p className="mt-2 text-[11px] leading-5 text-[#AAA8C0]">
                  The illustrative run processed 1.24M records successfully. Processing duration was 4m 26s.
                </p>
                <div className="mt-3 flex items-center gap-2 text-[10px] text-emerald-300">
                  <TrendingUp size={13} /> Performance and throughput analysis
                </div>
              </div>

              <div className="mt-3 rounded-xl border border-rose-400/15 bg-rose-400/[0.045] p-3.5">
                <div className="flex items-center gap-2 text-[11px] font-semibold text-rose-300">
                  <AlertTriangle size={15} /> Failure investigation
                </div>
                <p className="mt-2 text-xs font-semibold text-white">Sales Analytics ETL</p>
                <p className="mt-2 text-[11px] leading-5 text-[#AAA8C0]">
                  Example scenario: a schema mismatch was detected in a transformation step.
                </p>
                <div className="mt-3 rounded-lg border border-white/[0.08] bg-black/20 p-3">
                  <p className="text-[10px] text-[#85829E]">Example recommendation</p>
                  <p className="mt-1 text-[11px] leading-5 text-violet-200">
                    Validate the incoming column type before aggregation.
                  </p>
                </div>
              </div>

              <div className="mt-3 rounded-xl border border-violet-400/15 bg-violet-500/[0.05] p-3.5">
                <div className="flex items-center gap-2 text-[11px] font-semibold text-violet-300">
                  <Zap size={14} /> Continuous improvement
                </div>
                <p className="mt-2 text-[11px] leading-5 text-[#AAA8C0]">
                  Future insights will compare runs, identify data-quality changes and highlight performance regressions.
                </p>
              </div>

              <div className="mt-4 flex items-start gap-2 rounded-xl border border-violet-400/15 bg-violet-500/[0.07] p-3">
                <Sparkles size={15} className="mt-0.5 shrink-0 text-violet-300" />
                <p className="text-[10px] leading-5 text-[#B9B2D5]">
                  AI-powered analysis is on the product roadmap. These examples are illustrative, not live analysis.
                </p>
              </div>
              <div className="mt-4 flex items-center justify-between text-[10px] text-[#77758F]">
                <span className="flex items-center gap-1.5"><Database size={12} /> Pipeline intelligence</span>
                <span>Coming later</span>
              </div>
            </div>
          </Panel>
        </div>

        <footer className="mt-7 flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.07] pt-4 text-[10px] text-[#77758F]">
          <span>DataPulse AI · Pipeline intelligence workspace</span>
          <span>All dashboard figures are illustrative demo data</span>
        </footer>
      </div>
    </div>
  )
}
