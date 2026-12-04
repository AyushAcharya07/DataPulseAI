
import {
  Activity,
  ArrowUpRight,
  BrainCircuit,
  Clock3,
  Container,
  Database,
  FileCode2,
  ShieldCheck,
  Workflow,
} from 'lucide-react'

const features = [
  {
    number: '01',
    icon: FileCode2,
    title: 'Bring your own pipeline',
    description:
      'Register existing Python ETL scripts, dependency files and configurations without rewriting your code.',
    label: 'Pipeline registry',
    size: 'large',
  },
  {
    number: '02',
    icon: Container,
    title: 'Isolated execution',
    description:
      'Run pipelines inside controlled Docker environments instead of executing arbitrary scripts on the API server.',
    label: 'Execution engine',
    size: 'normal',
  },
  {
    number: '03',
    icon: Database,
    title: 'Flexible data inputs',
    description:
      'Associate input datasets with individual pipeline executions and organise their execution context.',
    label: 'Dataset management',
    size: 'normal',
  },
  {
    number: '04',
    icon: Activity,
    title: 'Execution monitoring',
    description:
      'Understand execution status, duration and available metrics through a unified monitoring experience.',
    label: 'Observability',
    size: 'normal',
  },
  {
    number: '05',
    icon: Clock3,
    title: 'Execution history',
    description:
      'Maintain execution records and inspect historical outcomes to understand how pipelines behave over time.',
    label: 'Execution metadata',
    size: 'normal',
  },
  {
    number: '06',
    icon: BrainCircuit,
    title: 'AI-powered investigation',
    description:
      'The planned intelligence layer will analyse failures, investigate execution logs and suggest possible corrective actions.',
    label: 'Planned capability',
    size: 'large',
    planned: true,
  },
]

export default function FeaturesSection() {
  return (
    <section
      id="features"
      className="relative isolate overflow-hidden bg-[#09091B] px-6 py-16 sm:px-10 lg:px-16 lg:py-24"
    >
      {/* Soft ambient lighting */}
      <div className="pointer-events-none absolute inset-0 -z-10">
        <div className="absolute -left-48 top-[10%] h-[480px] w-[480px] rounded-full bg-violet-700/[0.10] blur-[145px]" />
        <div className="absolute -right-48 top-[35%] h-[520px] w-[520px] rounded-full bg-indigo-600/[0.09] blur-[150px]" />
        <div className="absolute bottom-[-10%] left-[35%] h-[350px] w-[600px] rounded-full bg-violet-600/[0.08] blur-[140px]" />

        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_50%_50%,rgba(109,40,217,0.06),transparent_65%)]" />
      </div>

      {/* Delicate curved neon accents */}
      <div className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
        <svg
          className="absolute inset-0 h-full w-full"
          viewBox="0 0 1600 1000"
          preserveAspectRatio="none"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <defs>
            <linearGradient id="featuresWave" x1="0" y1="0" x2="1600" y2="0">
              <stop offset="0%" stopColor="#7C3AED" stopOpacity="0.02" />
              <stop offset="50%" stopColor="#A78BFA" stopOpacity="0.30" />
              <stop offset="100%" stopColor="#7C3AED" stopOpacity="0.03" />
            </linearGradient>

            <filter id="featuresGlow" x="-20%" y="-100%" width="140%" height="300%">
              <feGaussianBlur stdDeviation="6" />
            </filter>
          </defs>

          {/* Upper corner curves */}
          <path
            d="M-100 160 C130 -50 340 -30 510 120 S780 280 960 120"
            stroke="url(#featuresWave)"
            strokeWidth="2"
          />

          <path
            d="M-100 195 C130 -15 340 5 510 155 S780 315 960 155"
            stroke="#8B5CF6"
            strokeOpacity="0.09"
            strokeWidth="1.2"
          />

          {/* Right-side flowing curves */}
          <path
            d="M1050 20 C1230 160 1330 260 1500 210 S1690 100 1770 170"
            stroke="url(#featuresWave)"
            strokeWidth="2"
          />

          <path
            d="M1050 20 C1230 160 1330 260 1500 210 S1690 100 1770 170"
            stroke="#A78BFA"
            strokeOpacity="0.12"
            strokeWidth="8"
            filter="url(#featuresGlow)"
          />

          {/* Lower flowing accent */}
          <path
            d="M-100 850 C180 730 320 760 500 850 S830 950 1030 830 S1390 690 1700 850"
            stroke="url(#featuresWave)"
            strokeWidth="2.2"
          />

          <path
            d="M-100 880 C180 760 320 790 500 880 S830 980 1030 860 S1390 720 1700 880"
            stroke="#8B5CF6"
            strokeOpacity="0.10"
            strokeWidth="1.2"
          />
        </svg>
      </div>

      <div className="relative mx-auto max-w-[1400px]">
        {/* Section heading */}
        <div className="flex flex-col justify-between gap-8 lg:flex-row lg:items-end">
          <div className="max-w-3xl">
            <div className="mb-5 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.18em] text-violet-300">
              <Workflow size={16} />
              Platform capabilities
            </div>

            <h2 className="text-4xl font-semibold leading-tight tracking-[-0.045em] text-white sm:text-5xl lg:text-6xl">
              Powerful pipeline operations.
              <br />
              <span className="gradient-text">Without the complexity.</span>
            </h2>
          </div>

          <p className="max-w-md text-sm leading-7 text-[#AAA8C0] sm:text-base">
            A focused set of capabilities to manage your existing Python
            pipelines, understand their execution and build confidence
            in your data operations.
          </p>
        </div>

        {/* Feature cards */}
        <div className="mt-10 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {features.map((feature) => {
            const Icon = feature.icon

            return (
              <article
                key={feature.number}
                className="group relative isolate overflow-hidden rounded-2xl border border-white/[0.08] bg-[#111329]/85 p-6 backdrop-blur-md transition-all duration-300 hover:-translate-y-1 hover:border-violet-400/30 hover:bg-[#171832]"
              >
                {/* Card-specific ambient glow */}
                <div className="pointer-events-none absolute -right-16 -top-16 -z-10 h-48 w-48 rounded-full bg-violet-600/[0.07] blur-[65px] transition-all duration-500 group-hover:bg-violet-500/[0.17]" />

                <div className="relative flex items-start justify-between">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-violet-400/20 bg-violet-500/10 text-violet-300 transition-colors group-hover:border-violet-400/40 group-hover:bg-violet-500/20">
                    <Icon size={23} strokeWidth={1.8} />
                  </div>

                  <span className="font-mono text-xs text-[#66647F]">
                    / {feature.number}
                  </span>
                </div>

                <div className="relative mt-8">
                  <div className="mb-3 flex flex-wrap items-center gap-2">
                    <span className="text-[10px] font-semibold uppercase tracking-[0.13em] text-violet-300">
                      {feature.label}
                    </span>

                    {feature.planned && (
                      <span className="rounded-full border border-amber-400/20 bg-amber-400/[0.07] px-2 py-1 text-[9px] font-semibold text-amber-300">
                        Coming later
                      </span>
                    )}
                  </div>

                  <h3 className="text-xl font-semibold tracking-tight text-white">
                    {feature.title}
                  </h3>

                  <p className="mt-3 text-sm leading-7 text-[#AAA8C0]">
                    {feature.description}
                  </p>
                </div>

                <div className="relative mt-7 flex items-center justify-between border-t border-white/[0.07] pt-5">
                  <span className="text-[10px] text-[#77758F]">
                    DATAPULSE AI
                  </span>

                  <ArrowUpRight
                    size={17}
                    className="text-[#77758F] transition-all group-hover:-translate-y-1 group-hover:translate-x-1 group-hover:text-violet-300"
                  />
                </div>
              </article>
            )
          })}
        </div>

        {/* Bottom callout */}
        <div className="relative mt-10 flex flex-col gap-4 overflow-hidden rounded-2xl border border-violet-400/20 bg-gradient-to-r from-violet-500/[0.09] to-indigo-500/[0.05] p-6 backdrop-blur-md sm:flex-row sm:items-center sm:justify-between sm:p-8">
          <div className="pointer-events-none absolute -right-20 -top-28 h-64 w-64 rounded-full bg-violet-500/[0.12] blur-[90px]" />

          <div className="relative flex items-start gap-4">
            <div className="rounded-xl border border-violet-400/20 bg-violet-500/10 p-3 text-violet-300">
              <ShieldCheck size={23} />
            </div>

            <div>
              <h3 className="font-semibold text-white">
                Your code. Your pipelines. Your control.
              </h3>

              <p className="mt-1 text-xs leading-6 text-[#AAA8C0] sm:text-sm">
                DataPulse AI is designed to work with your existing Python
                pipeline workflows.
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
