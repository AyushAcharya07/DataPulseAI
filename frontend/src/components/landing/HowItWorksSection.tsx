
import {
  ArrowDown,
  ArrowRight,
  CheckCircle2,
  Code2,
  Container,
  Database,
  FileCode2,
  Layers3,
  ShieldCheck,
} from 'lucide-react'

const steps = [
  {
    number: '01',
    icon: FileCode2,
    title: 'Register your pipeline',
    description:
      'Bring your existing Python ETL script, dependency file and configuration. Register it in your central pipeline workspace.',
    details: ['Python script', 'Requirements file', 'Pipeline configuration'],
    accent: 'violet',
  },
  {
    number: '02',
    icon: Database,
    title: 'Prepare your execution',
    description:
      'Choose the registered pipeline and provide the input data required for an individual execution.',
    details: ['Select pipeline', 'Provide input data', 'Configure execution'],
    accent: 'blue',
  },
  {
    number: '03',
    icon: Container,
    title: 'Execute in isolation',
    description:
      'The execution engine prepares a controlled Docker environment and runs your pipeline independently.',
    details: ['Docker environment', 'Dependency installation', 'Isolated runtime'],
    accent: 'purple',
  },
  {
    number: '04',
    icon: Layers3,
    title: 'Inspect the outcome',
    description:
      'Review execution status, available metadata and output information to understand the result.',
    details: ['Execution status', 'Duration and metadata', 'Execution history'],
    accent: 'emerald',
  },
]

const accentStyles: Record<string, string> = {
  violet: 'border-violet-400/20 bg-violet-500/10 text-violet-300',
  blue: 'border-blue-400/20 bg-blue-500/10 text-blue-300',
  purple: 'border-purple-400/20 bg-purple-500/10 text-purple-300',
  emerald: 'border-emerald-400/20 bg-emerald-500/10 text-emerald-300',
}

export default function HowItWorksSection() {
  return (
    <section
      id="how-it-works"
      className="relative isolate overflow-hidden bg-[#0C0D20] px-6 py-16 sm:px-10 lg:px-16 lg:py-24"
    >
      {/* Ambient lighting */}
      <div className="pointer-events-none absolute inset-0 -z-10">
        <div className="absolute -left-48 top-[15%] h-[450px] w-[550px] rounded-full bg-violet-700/[0.10] blur-[145px]" />
        <div className="absolute -right-48 top-[30%] h-[500px] w-[550px] rounded-full bg-indigo-600/[0.09] blur-[150px]" />
        <div className="absolute bottom-[-10%] left-[30%] h-[350px] w-[600px] rounded-full bg-violet-600/[0.09] blur-[140px]" />
      </div>

      {/* Flowing workflow wave */}
      <div className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
        <svg
          className="absolute inset-0 h-full w-full"
          viewBox="0 0 1600 1000"
          preserveAspectRatio="none"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <defs>
            <linearGradient
              id="workflowWave"
              x1="0"
              y1="0"
              x2="1600"
              y2="0"
            >
              <stop offset="0%" stopColor="#7C3AED" stopOpacity="0.04" />
              <stop offset="30%" stopColor="#A78BFA" stopOpacity="0.38" />
              <stop offset="70%" stopColor="#8B5CF6" stopOpacity="0.42" />
              <stop offset="100%" stopColor="#7C3AED" stopOpacity="0.05" />
            </linearGradient>

            <filter
              id="workflowWaveGlow"
              x="-20%"
              y="-100%"
              width="140%"
              height="300%"
            >
              <feGaussianBlur stdDeviation="8" />
            </filter>
          </defs>

          {/* Upper atmospheric curves */}
          <path
            d="M-100 120 C150 0 320 20 480 120 S760 260 940 150 S1280 -10 1480 90 S1640 130 1720 70"
            stroke="url(#workflowWave)"
            strokeWidth="2"
          />

          <path
            d="M-100 145 C150 25 320 45 480 145 S760 285 940 175 S1280 15 1480 115 S1640 155 1720 95"
            stroke="#8B5CF6"
            strokeOpacity="0.12"
            strokeWidth="1.2"
          />

          {/* Main workflow wave */}
          <path
            d="M-100 490 C120 350 270 365 440 470 S730 600 900 480 S1200 330 1390 435 S1580 535 1720 430"
            stroke="#8B5CF6"
            strokeOpacity="0.20"
            strokeWidth="18"
            filter="url(#workflowWaveGlow)"
          />

          <path
            d="M-100 490 C120 350 270 365 440 470 S730 600 900 480 S1200 330 1390 435 S1580 535 1720 430"
            stroke="url(#workflowWave)"
            strokeWidth="2.5"
          />

          <path
            d="M-100 515 C120 375 270 390 440 495 S730 625 900 505 S1200 355 1390 460 S1580 560 1720 455"
            stroke="#A78BFA"
            strokeOpacity="0.13"
            strokeWidth="1.2"
          />

          {/* Lower flowing curves */}
          <path
            d="M-100 850 C160 730 330 760 510 850 S800 950 980 845 S1300 720 1480 810 S1630 860 1720 800"
            stroke="url(#workflowWave)"
            strokeWidth="2"
          />

          <path
            d="M-100 875 C160 755 330 785 510 875 S800 975 980 870 S1300 745 1480 835 S1630 885 1720 825"
            stroke="#7C3AED"
            strokeOpacity="0.14"
            strokeWidth="1.2"
          />
        </svg>
      </div>

      <div className="relative mx-auto max-w-[1400px]">
        {/* Section heading */}
        <div className="mx-auto max-w-3xl text-center">
          <div className="mb-5 inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.18em] text-violet-300">
            <Code2 size={16} />
            How it works
          </div>

          <h2 className="text-4xl font-semibold leading-tight tracking-[-0.045em] text-white sm:text-5xl lg:text-6xl">
            From Python script
            <br />
            <span className="gradient-text">to pipeline visibility.</span>
          </h2>

          <p className="mx-auto mt-6 max-w-2xl text-sm leading-7 text-[#AAA8C0] sm:text-base">
            A straightforward workflow for bringing your existing data
            pipelines into a unified execution and management environment.
          </p>
        </div>

        {/* Workflow steps */}
        <div className="relative mt-12 grid gap-5 md:grid-cols-2 xl:grid-cols-4">
          {/* Desktop connecting line */}
          <div className="pointer-events-none absolute left-[12%] right-[12%] top-[38px] hidden border-t border-dashed border-violet-400/35 xl:block" />

          {steps.map((step, index) => {
            const Icon = step.icon

            return (
              <article
                key={step.number}
                className="group relative rounded-2xl border border-white/[0.08] bg-[#121329]/90 p-6 shadow-[0_12px_45px_rgba(0,0,0,0.12)] backdrop-blur-md transition-all duration-300 hover:-translate-y-1 hover:border-violet-400/30 hover:bg-[#171832]"
              >
                {/* Step icon */}
                <div className="relative z-10 flex items-center justify-between">
                  <div
                    className={`relative flex h-[76px] w-[76px] items-center justify-center rounded-2xl border ${accentStyles[step.accent]} transition-transform duration-300 group-hover:scale-105`}
                  >
                    <div className="pointer-events-none absolute inset-0 rounded-2xl bg-current opacity-[0.035] blur-xl" />
                    <Icon size={30} strokeWidth={1.7} />
                  </div>

                  <span className="font-mono text-sm text-[#77758F]">
                    STEP / {step.number}
                  </span>
                </div>

                <h3 className="mt-8 text-xl font-semibold text-white">
                  {step.title}
                </h3>

                <p className="mt-4 min-h-[112px] text-sm leading-7 text-[#AAA8C0]">
                  {step.description}
                </p>

                <div className="mt-5 space-y-3 border-t border-white/[0.07] pt-5">
                  {step.details.map((detail) => (
                    <div
                      key={detail}
                      className="flex items-center gap-2 text-xs text-[#B9B5D0]"
                    >
                      <CheckCircle2
                        size={14}
                        className="shrink-0 text-violet-400"
                      />
                      {detail}
                    </div>
                  ))}
                </div>

                {index !== steps.length - 1 && (
                  <div className="mt-6 flex items-center justify-end text-[#77758F] xl:hidden">
                    <ArrowDown size={17} />
                  </div>
                )}

                {index !== steps.length - 1 && (
                  <div className="absolute -right-3 top-[38px] z-20 hidden h-7 w-7 items-center justify-center rounded-full border border-violet-400/25 bg-[#171832] text-violet-300 xl:flex">
                    <ArrowRight size={14} />
                  </div>
                )}
              </article>
            )
          })}
        </div>

        {/* Bottom callout */}
        <div className="relative mt-8 flex flex-col gap-5 overflow-hidden rounded-2xl border border-violet-400/20 bg-gradient-to-r from-violet-500/[0.09] to-indigo-500/[0.05] p-7 backdrop-blur-md sm:flex-row sm:items-center sm:justify-between sm:p-9">
          <div className="pointer-events-none absolute -right-20 -top-28 h-64 w-64 rounded-full bg-violet-500/[0.12] blur-[90px]" />

          <div className="relative flex items-start gap-4">
            <div className="rounded-xl border border-violet-400/20 bg-violet-500/10 p-3 text-violet-300">
              <ShieldCheck size={24} />
            </div>

            <div>
              <h3 className="font-semibold text-white">
                Your pipeline stays yours.
              </h3>
              <p className="mt-2 max-w-2xl text-xs leading-6 text-[#AAA8C0] sm:text-sm">
                DataPulse AI manages the registration and execution workflow
                while your Python pipeline remains your own code.
              </p>
            </div>
          </div>

          <a
            href="#get-started"
            className="relative inline-flex shrink-0 items-center gap-2 text-sm font-semibold text-violet-300 transition-colors hover:text-white"
          >
            Get started
            <ArrowRight size={16} />
          </a>
        </div>
      </div>
    </section>
  )
}
