
import {
  Activity,
  ArrowRight,
  BarChart3,
  CalendarDays,
  Check,
  ChevronDown,
  CircleAlert,
  CircleCheck,
  Database,
  Layers3,
  Play,
  Settings,
  Sparkles,
  Users,
  Workflow,
  X,
} from 'lucide-react'

const executions = [
  { name: 'customer_etl', duration: '2 min 14 s', status: 'Success' },
  { name: 'sales_analytics_etl', duration: '4 min 37 s', status: 'Failed' },
  { name: 'inventory_etl', duration: '3 min 08 s', status: 'Success' },
]

const features = [
  {
    icon: Layers3,
    title: 'Unified Pipeline Platform',
    description: 'Register, orchestrate and manage data pipelines in one place.',
  },
  {
    icon: BarChart3,
    title: 'Real-time Visibility',
    description: 'Track executions, monitor health and detect issues early.',
  },
  {
    icon: Sparkles,
    title: 'AI-driven Investigation',
    description: 'Go from failure to fix with intelligent, contextual insights.',
  },
  {
    icon: Users,
    title: 'Built for Teams',
    description: 'Secure, scalable and ready for real-world data operations.',
  },
]


export default function HeroSection() {
  return (
    <section className="relative isolate overflow-hidden bg-[#09091B]">
      {/* Background lighting */}
      <div className="pointer-events-none absolute inset-0 -z-20">
        <div className="absolute -right-[10%] top-[5%] h-[700px] w-[750px] rounded-full bg-violet-700/20 blur-[150px]" />
        <div className="absolute left-[20%] top-[20%] h-[500px] w-[600px] rounded-full bg-indigo-600/10 blur-[150px]" />
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_72%_43%,rgba(124,58,237,0.20),transparent_52%)]" />
      </div>

      {/* Decorative SVG waves behind the screens */}
      <div className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
        <svg
          className="absolute inset-0 h-full w-full"
          viewBox="0 0 1600 950"
          preserveAspectRatio="xMidYMid slice"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <defs>
            <linearGradient id="topWave" x1="850" y1="0" x2="1300" y2="230">
              <stop stopColor="#6D28D9" stopOpacity="0.05" />
              <stop offset=".5" stopColor="#A78BFA" />
              <stop offset="1" stopColor="#7C3AED" stopOpacity="0.15" />
            </linearGradient>

            <linearGradient id="bottomWave" x1="0" y1="820" x2="1600" y2="820">
              <stop stopColor="#7C3AED" stopOpacity=".1" />
              <stop offset=".35" stopColor="#A78BFA" />
              <stop offset=".65" stopColor="#8B5CF6" />
              <stop offset="1" stopColor="#6D28D9" stopOpacity=".1" />
            </linearGradient>

            <linearGradient id="waveFill" x1="800" y1="750" x2="800" y2="950">
              <stop stopColor="#8B5CF6" stopOpacity=".19" />
              <stop offset="1" stopColor="#8B5CF6" stopOpacity="0" />
            </linearGradient>

            <filter id="waveGlow" x="-30%" y="-100%" width="160%" height="300%">
              <feGaussianBlur stdDeviation="9" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>

          {/* Upper orbital arc */}
          <path
            d="M850 165 C970 -55 1190 -85 1320 65"
            stroke="url(#topWave)"
            strokeWidth="2"
            filter="url(#waveGlow)"
          />

          <path
            d="M900 165 C1030 -30 1190 -45 1300 75"
            stroke="#A78BFA"
            strokeOpacity=".25"
            strokeWidth="1"
          />

          {/* Sweeping lower wave */}
          <path
            d="M-100 820 C100 710 220 740 380 825 C540 910 720 895 870 800 C1030 700 1160 680 1310 770 C1430 840 1530 850 1700 735 L1700 1050 L-100 1050 Z"
            fill="url(#waveFill)"
          />

          <path
            d="M-100 820 C100 710 220 740 380 825 C540 910 720 895 870 800 C1030 700 1160 680 1310 770 C1430 840 1530 850 1700 735"
            stroke="url(#bottomWave)"
            strokeWidth="2.5"
            filter="url(#waveGlow)"
          />

          <path
            d="M-100 850 C110 750 245 790 390 865 C555 950 720 930 900 835 C1050 755 1180 730 1320 810 C1470 900 1550 875 1700 790"
            stroke="#A78BFA"
            strokeOpacity=".22"
            strokeWidth="1.2"
          />

          <path
            d="M-100 870 C110 770 245 810 390 885 C555 970 720 950 900 855 C1050 775 1180 750 1320 830 C1470 920 1550 895 1700 810"
            stroke="#7C3AED"
            strokeOpacity=".18"
            strokeWidth="12"
            filter="url(#waveGlow)"
          />
        </svg>
      </div>


      {/* Main hero */}
      <div
        id="top"
        className="mx-auto grid max-w-[1700px] items-center gap-5 px-6 pb-5 pt-10 sm:px-10 lg:grid-cols-[0.75fr_1.25fr] lg:px-10 lg:pt-12 xl:px-12"
      >
        {/* Left content */}
        <div className="relative z-30 mx-auto max-w-[570px] text-center lg:mx-0 lg:text-left">
          <div className="mb-7 inline-flex items-center gap-2 rounded-full border border-violet-400/40 bg-violet-500/10 px-4 py-2 text-xs font-medium text-violet-100 shadow-[0_0_25px_rgba(139,92,246,0.12)]">
            <ZapIcon />
            AI-Native Data Operations
          </div>

          <h1 className="text-5xl font-semibold leading-[1.03] tracking-[-0.055em] text-white sm:text-6xl xl:text-[76px]">
            Turn data into
            <br />
            <span className="gradient-text">decisions.</span>
          </h1>

          <p className="mt-6 max-w-[500px] text-lg leading-relaxed text-[#C2BED8] sm:text-xl lg:text-[23px]">
            AI-powered pipeline intelligence for modern teams.
          </p>

          <div className="mt-9 flex flex-col justify-center gap-4 sm:flex-row lg:justify-start">
            <a
              href="#get-started"
              className="group inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-500 to-violet-600 px-7 py-4 text-sm font-semibold text-white shadow-[0_8px_35px_rgba(124,58,237,0.4)] transition-all hover:-translate-y-1 hover:shadow-[0_12px_45px_rgba(124,58,237,0.55)]"
            >
              Get started
              <ArrowRight size={17} className="transition-transform group-hover:translate-x-1" />
            </a>

            <a
              href="#platform"
              className="inline-flex items-center justify-center gap-3 rounded-xl border border-violet-300/50 bg-white/[0.025] px-7 py-4 text-sm font-semibold text-white transition-all hover:border-violet-300 hover:bg-violet-500/10"
            >
              <Play size={16} />
              View platform
            </a>
          </div>

          <div className="mt-9 flex flex-wrap justify-center gap-x-5 gap-y-4 text-xs font-medium text-[#D4D0E5] lg:justify-start">
            {[
              'Register & run pipelines',
              'Monitor in real time',
              'Investigate with AI',
            ].map((item) => (
              <span key={item} className="inline-flex items-center gap-2">
                <Check size={16} className="text-violet-400" />
                {item}
              </span>
            ))}
          </div>
        </div>

        {/* Three-screen composition */}
        <div className="relative mx-auto w-full max-w-[1050px]">
          <div className="pointer-events-none absolute inset-[10%] rounded-full bg-violet-600/25 blur-[110px]" />

          {/* Main dashboard: rear layer */}
          <div className="relative z-10 mx-auto w-[94%] [perspective:1800px]">
            <div className="relative overflow-hidden rounded-[24px] border border-violet-300/50 bg-[#111329]/95 shadow-[0_35px_100px_rgba(0,0,0,0.65),0_0_25px_rgba(139,92,246,0.3),0_0_70px_rgba(139,92,246,0.12)] [transform:rotateY(-8deg)_rotateX(3deg)_rotateZ(-3deg)] [transform-style:preserve-3d]">
              {/* Neon top edge */}
              <div className="pointer-events-none absolute inset-x-0 top-0 z-20 h-px bg-gradient-to-r from-transparent via-violet-300 to-transparent shadow-[0_0_15px_3px_rgba(167,139,250,0.7)]" />

              <div className="flex items-center justify-between border-b border-white/10 bg-[#191832] px-3 py-3 sm:px-5 sm:py-4">
                <div className="flex items-center gap-2">
                  <Activity size={17} className="text-violet-400" />
                  <span className="text-xs font-semibold text-white">
                    DataPulse <span className="text-violet-400">AI</span>
                  </span>
                </div>

                <div className="flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[9px] text-[#C4C0DA]">
                  <CalendarDays size={11} />
                  Last 7 days
                  <ChevronDown size={10} />
                </div>

                <div className="flex h-7 w-7 items-center justify-center rounded-full bg-gradient-to-br from-violet-400 to-indigo-500 text-xs font-bold text-white">
                  A
                </div>
              </div>

              <div className="flex min-h-[350px] sm:min-h-[420px]">
                <aside className="hidden w-[115px] shrink-0 border-r border-white/[0.07] bg-[#11132B] p-3 sm:block">
                  <div className="mb-7 flex items-center gap-1.5 px-2">
                    <Activity size={15} className="text-violet-400" />
                    <span className="text-[9px] font-semibold text-white">
                      Workspace
                    </span>
                  </div>

                  <div className="space-y-2">
                    {[
                      { icon: BarChart3, name: 'Overview', active: true },
                      { icon: Workflow, name: 'Pipelines' },
                      { icon: Activity, name: 'Executions' },
                      { icon: Sparkles, name: 'AI Insights' },
                      { icon: Database, name: 'Reports' },
                    ].map(({ icon: Icon, name, active }) => (
                      <div
                        key={name}
                        className={`flex items-center gap-2 rounded-lg px-2 py-2 text-[9px] ${
                          active
                            ? 'bg-violet-500/25 text-violet-200'
                            : 'text-[#9693B0]'
                        }`}
                      >
                        <Icon size={12} />
                        {name}
                      </div>
                    ))}
                  </div>

                  <div className="mt-24 flex items-center gap-2 px-2 text-[9px] text-[#9693B0]">
                    <Settings size={12} />
                    Settings
                  </div>
                </aside>

                <div className="min-w-0 flex-1 p-3 sm:p-5">
                  <div className="mb-4">
                    <div className="text-[8px] text-[#9290AE] sm:text-[9px]">
                      WORKSPACE / OVERVIEW
                    </div>
                    <h2 className="mt-1 text-sm font-semibold text-white sm:text-lg">
                      Good evening, Ayush 👋
                    </h2>
                    <p className="mt-1 text-[8px] text-[#9290AE] sm:text-[9px]">
                      Here's what's happening with your data pipelines.
                    </p>
                  </div>

                  <div className="grid grid-cols-2 gap-2 xl:grid-cols-4">
                    <DashboardMetric label="Total Pipelines" value="24" icon={<Workflow size={14} />} />
                    <DashboardMetric label="Successful Runs" value="1,284" icon={<CircleCheck size={14} />} trend="+12%" />
                    <DashboardMetric label="Failed Runs" value="12" icon={<CircleAlert size={14} />} trend="-25%" />
                    <DashboardMetric label="Success Rate" value="98.7%" icon={<Activity size={14} />} />
                  </div>

                  <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-[1.35fr_0.85fr]">
                    <div className="rounded-xl border border-white/10 bg-[#171A36] p-3">
                      <div className="text-[10px] font-semibold text-white sm:text-[11px]">
                        Execution Trends
                      </div>

                      <div className="mt-4 flex h-[115px] items-end justify-around gap-2 border-b border-white/10 px-2">
                        {[48, 68, 60, 85, 70, 94, 105].map((height, index) => (
                          <div key={index} className="flex h-full flex-1 flex-col justify-end">
                            <div
                              className="rounded-t-md bg-gradient-to-t from-violet-700 to-violet-400 shadow-[0_0_16px_rgba(139,92,246,0.35)]"
                              style={{ height: `${height}px` }}
                            />
                          </div>
                        ))}
                      </div>

                      <div className="mt-2 flex justify-between text-[8px] text-[#9290AE]">
                        {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((day) => (
                          <span key={day}>{day}</span>
                        ))}
                      </div>
                    </div>

                    <div className="rounded-xl border border-white/10 bg-[#171A36] p-3">
                      <div className="text-[10px] font-semibold text-white sm:text-[11px]">
                        Pipeline Health
                      </div>

                      <div className="mt-4 flex items-center justify-center">
                        <div className="flex h-[92px] w-[92px] items-center justify-center rounded-full bg-[conic-gradient(#34D399_0deg_300deg,#FBBF24_300deg_330deg,#FB7185_330deg_360deg)]">
                          <div className="flex h-[66px] w-[66px] flex-col items-center justify-center rounded-full bg-[#171A36]">
                            <span className="text-lg font-bold text-white">24</span>
                            <span className="text-[8px] text-[#9290AE]">Pipelines</span>
                          </div>
                        </div>
                      </div>

                      <div className="mt-3 space-y-1 text-[8px] text-[#B8B4CF]">
                        <HealthLegend color="bg-emerald-400" label="Healthy" value="20" />
                        <HealthLegend color="bg-amber-300" label="Warning" value="2" />
                        <HealthLegend color="bg-rose-400" label="Failed" value="2" />
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="border-t border-white/[0.07] px-3 py-2 text-center text-[7px] tracking-wide text-[#9E99BC]">
                CONCEPTUAL PRODUCT PREVIEW · ILLUSTRATIVE DATA
              </div>
            </div>
          </div>

          {/* Recent Executions: foreground left */}
          <div className="relative z-30 mx-auto mt-[-35px] w-[90%] rounded-2xl border border-violet-300/50 bg-gradient-to-br from-[#252344]/95 to-[#14162F]/95 p-4 shadow-[0_25px_70px_rgba(0,0,0,0.65),0_0_28px_rgba(139,92,246,0.25)] backdrop-blur-2xl sm:absolute sm:bottom-[3%] sm:left-[-1%] sm:mt-0 sm:w-[47%] sm:rotate-[2deg]">
            <div className="mb-3 flex items-center justify-between">
              <span className="text-xs font-semibold text-white">Recent Executions</span>
              <Activity size={15} className="text-violet-400" />
            </div>

            {executions.map((execution) => (
              <div key={execution.name} className="flex items-center justify-between gap-2 border-t border-white/[0.07] py-2">
                <div className="flex min-w-0 items-center gap-2">
                  {execution.status === 'Success' ? (
                    <CircleCheck size={13} className="shrink-0 text-emerald-400" />
                  ) : (
                    <X size={13} className="shrink-0 text-rose-400" />
                  )}
                  <span className="truncate text-[9px] text-[#D4D0E5]">{execution.name}</span>
                </div>
                <span className="shrink-0 text-[8px] text-[#9290AE]">{execution.duration}</span>
                <span className={`shrink-0 rounded-full px-2 py-1 text-[8px] font-semibold ${
                  execution.status === 'Success'
                    ? 'bg-emerald-400/15 text-emerald-300'
                    : 'bg-rose-400/15 text-rose-300'
                }`}>
                  {execution.status}
                </span>
              </div>
            ))}
          </div>

          {/* AI Insights: foreground right */}
          <div className="relative z-40 mx-auto mt-4 w-[90%] rounded-2xl border border-violet-300/60 bg-gradient-to-br from-[#282248]/95 to-[#17172F]/95 p-4 shadow-[0_25px_75px_rgba(0,0,0,0.7),0_0_35px_rgba(139,92,246,0.3)] backdrop-blur-2xl sm:absolute sm:bottom-[1%] sm:right-[-1%] sm:mt-0 sm:w-[48%] sm:rotate-[-2deg]">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Sparkles size={17} className="text-violet-300" />
                <span className="text-sm font-semibold text-white">AI Insights</span>
              </div>
              <span className="rounded-full border border-violet-400/30 bg-violet-400/10 px-2 py-1 text-[8px] text-violet-200">
                Planned capability
              </span>
            </div>

            <div className="mt-3 rounded-xl border border-violet-300/20 bg-white/[0.045] p-3">
              <div className="flex items-center gap-2 text-[10px] font-semibold text-amber-300">
                <CircleAlert size={14} />
                Example: pipeline failure detected
              </div>

              <p className="mt-2 text-[9px] leading-relaxed text-[#C4C0DA]">
                Future AI investigation could analyse execution logs, identify
                likely causes and suggest corrective actions.
              </p>

              <div className="mt-3 flex items-center justify-between text-[9px] text-violet-300">
                <span className="flex items-center gap-1">
                  <Sparkles size={11} />
                  AI investigation preview
                </span>
                <ArrowRight size={13} />
              </div>
            </div>
          </div>

          {/* Screen glow */}
          <div className="pointer-events-none absolute bottom-[5%] left-[10%] right-[10%] h-24 rounded-full bg-violet-600/25 blur-[65px]" />
        </div>
      </div>

      {/* Feature strip */}
      <div className="relative z-20 mx-auto mt-9 grid max-w-[1600px] grid-cols-1 gap-7 border-t border-white/10 px-6 pb-9 pt-7 sm:grid-cols-2 sm:px-10 xl:grid-cols-4 xl:px-12">
        {features.map(({ icon: Icon, title, description }, index) => (
          <div
            key={title}
            className={`flex gap-4 ${
              index > 0 ? 'xl:border-l xl:border-white/10 xl:pl-7' : ''
            }`}
          >
            <div className="shrink-0 pt-1 text-violet-400">
              <Icon size={31} strokeWidth={1.8} />
            </div>
            <div>
              <h3 className="text-sm font-semibold text-white sm:text-base">{title}</h3>
              <p className="mt-2 max-w-[250px] text-xs leading-relaxed text-[#AAA8C0]">
                {description}
              </p>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}

function ZapIcon() {
  return <Sparkles size={15} className="text-violet-300" />
}

function DashboardMetric({
  label,
  value,
  icon,
  trend,
}: {
  label: string
  value: string
  icon: React.ReactNode
  trend?: string
}) {
  return (
    <div className="min-w-0 rounded-xl border border-white/10 bg-[#171A36] p-2.5 sm:p-3">
      <div className="flex items-center justify-between gap-1">
        <span className="truncate text-[8px] text-[#AAA8C0] sm:text-[9px]">{label}</span>
        <span className="shrink-0 text-violet-300">{icon}</span>
      </div>
      <div className="mt-2 flex flex-wrap items-baseline justify-between gap-1">
        <span className="text-lg font-bold tracking-tight text-white sm:text-xl">{value}</span>
        {trend && <span className="text-[8px] font-semibold text-emerald-400">{trend}</span>}
      </div>
    </div>
  )
}

function HealthLegend({
  color,
  label,
  value,
}: {
  color: string
  label: string
  value: string
}) {
  return (
    <div className="flex items-center justify-between gap-2">
      <span className="flex items-center gap-1.5">
        <span className={`h-2 w-2 rounded-full ${color}`} />
        {label}
      </span>
      <span>{value}</span>
    </div>
  )
}
