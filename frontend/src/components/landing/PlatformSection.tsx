
import {
  ArrowRight,
  Code2,
  Container,
  Database,
  History,
  ShieldCheck,
  Workflow,
} from 'lucide-react'

const capabilities = [
  {
    number: '01',
    icon: Code2,
    title: 'Bring your own code',
    description:
      'Register existing Python ETL scripts without rewriting your pipeline or changing your development workflow.',
    tags: ['Python', 'Requirements.txt'],
  },
  {
    number: '02',
    icon: Container,
    title: 'Isolated execution',
    description:
      'Execute pipelines in controlled Docker environments with dedicated workspaces and execution boundaries.',
    tags: ['Docker', 'Isolation'],
  },
  {
    number: '03',
    icon: Database,
    title: 'Manage your data',
    description:
      'Provide input datasets for individual executions and keep pipeline execution records organised.',
    tags: ['Datasets', 'Storage'],
  },
  {
    number: '04',
    icon: History,
    title: 'Execution visibility',
    description:
      'Keep track of pipeline executions, statuses, duration and available execution metadata.',
    tags: ['History', 'Monitoring'],
  },
]

export default function PlatformSection() {
  return (
    <section
      id="platform"
      className="relative isolate overflow-hidden bg-[#0C0D20] px-6 pb-16 pt-10 sm:px-10 lg:px-16 lg:pb-20 lg:pt-12"
    >
      {/* Atmospheric purple lighting */}
      <div className="pointer-events-none absolute inset-0 -z-10">
        <div className="absolute -left-48 top-0 h-[420px] w-[650px] rounded-full bg-violet-700/10 blur-[140px]" />
        <div className="absolute -right-40 top-40 h-[450px] w-[550px] rounded-full bg-violet-600/[0.12] blur-[140px]" />
        <div className="absolute bottom-0 left-[25%] h-[300px] w-[700px] rounded-full bg-indigo-600/[0.08] blur-[130px]" />

        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_50%_35%,rgba(109,40,217,0.09),transparent_65%)]" />
      </div>

      {/* Flowing wave background */}
      <div className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
        <svg
          className="absolute left-0 top-0 h-full w-full opacity-80"
          viewBox="0 0 1600 1000"
          preserveAspectRatio="none"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <defs>
            <linearGradient id="platformWaveStroke" x1="0" y1="0" x2="1600" y2="0">
              <stop offset="0%" stopColor="#6D28D9" stopOpacity="0.08" />
              <stop offset="45%" stopColor="#A78BFA" stopOpacity="0.5" />
              <stop offset="100%" stopColor="#7C3AED" stopOpacity="0.12" />
            </linearGradient>

            <linearGradient id="platformWaveFill" x1="0" y1="0" x2="0" y2="1000">
              <stop offset="0%" stopColor="#7C3AED" stopOpacity="0.01" />
              <stop offset="100%" stopColor="#6D28D9" stopOpacity="0.13" />
            </linearGradient>

            <filter id="platformWaveGlow" x="-20%" y="-50%" width="140%" height="200%">
              <feGaussianBlur stdDeviation="8" />
            </filter>
          </defs>

          {/* Upper flowing wave */}
          <path
            d="M-100 90 C180 -30 300 50 470 130 C650 220 790 190 950 100 C1130 0 1290 10 1430 100 C1530 160 1640 145 1720 90 L1720 390 C1510 440 1440 350 1290 300 C1110 235 1010 290 850 370 C650 470 490 400 330 320 C150 230 50 250 -100 310 Z"
            fill="url(#platformWaveFill)"
          />

          <path
            d="M-100 90 C180 -30 300 50 470 130 C650 220 790 190 950 100 C1130 0 1290 10 1430 100 C1530 160 1640 145 1720 90"
            stroke="#8B5CF6"
            strokeOpacity="0.16"
            strokeWidth="2"
          />

          <path
            d="M-100 115 C180 5 300 75 470 155 C650 245 790 215 950 125 C1130 25 1290 35 1430 125 C1530 185 1640 170 1720 115"
            stroke="url(#platformWaveStroke)"
            strokeWidth="3"
          />

          {/* Main central wave */}
          <path
            d="M-100 430 C100 330 250 350 420 445 C590 540 720 550 900 455 C1080 360 1200 340 1370 420 C1500 480 1600 470 1720 390"
            stroke="#7C3AED"
            strokeOpacity="0.16"
            strokeWidth="20"
            filter="url(#platformWaveGlow)"
          />

          <path
            d="M-100 430 C100 330 250 350 420 445 C590 540 720 550 900 455 C1080 360 1200 340 1370 420 C1500 480 1600 470 1720 390"
            stroke="url(#platformWaveStroke)"
            strokeWidth="2"
          />

          <path
            d="M-100 455 C100 355 250 375 420 470 C590 565 720 575 900 480 C1080 385 1200 365 1370 445 C1500 505 1600 495 1720 415"
            stroke="#A78BFA"
            strokeOpacity="0.15"
            strokeWidth="1.5"
          />

          {/* Lower wave */}
          <path
            d="M-100 800 C120 680 260 700 440 790 C620 880 760 890 930 800 C1100 710 1240 680 1400 760 C1520 820 1620 800 1720 740 L1720 1050 L-100 1050 Z"
            fill="url(#platformWaveFill)"
          />

          <path
            d="M-100 800 C120 680 260 700 440 790 C620 880 760 890 930 800 C1100 710 1240 680 1400 760 C1520 820 1620 800 1720 740"
            stroke="#8B5CF6"
            strokeOpacity="0.24"
            strokeWidth="2"
          />

          <path
            d="M-100 825 C120 705 260 725 440 815 C620 905 760 915 930 825 C1100 735 1240 705 1400 785 C1520 845 1620 825 1720 765"
            stroke="#7C3AED"
            strokeOpacity="0.18"
            strokeWidth="12"
            filter="url(#platformWaveGlow)"
          />
        </svg>
      </div>

      <div className="relative mx-auto max-w-[1400px]">
        <div className="max-w-5xl">
          <div className="mb-5 inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.18em] text-violet-300">
            <Workflow size={16} />
            The platform
          </div>

          <h2 className="text-4xl font-semibold leading-tight tracking-[-0.045em] text-white sm:text-5xl lg:text-6xl">
            Everything your pipelines need.
            <br />
            <span className="gradient-text">One unified workspace.</span>
          </h2>

          <p className="mt-6 max-w-2xl text-base leading-8 text-[#AAA8C0] sm:text-lg">
            From registering your Python scripts to inspecting execution
            history, DataPulse AI brings your pipeline operations together
            in one place.
          </p>
        </div>

        <div className="mt-10 grid gap-4 sm:grid-cols-2">
          {capabilities.map(({ number, icon: Icon, title, description, tags }) => (
            <article
              key={number}
              className="group rounded-2xl border border-white/[0.08] bg-[#121329]/85 p-6 backdrop-blur-sm transition-all duration-300 hover:-translate-y-1 hover:border-violet-400/30 hover:bg-[#171832]"
            >
              <div className="flex items-start justify-between">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-violet-400/20 bg-violet-500/10 text-violet-300 transition-colors group-hover:bg-violet-500/20">
                  <Icon size={23} />
                </div>

                <span className="font-mono text-xs text-[#66647F]">
                  / {number}
                </span>
              </div>

              <h3 className="mt-7 text-xl font-semibold text-white">
                {title}
              </h3>

              <p className="mt-3 max-w-lg text-sm leading-7 text-[#AAA8C0]">
                {description}
              </p>

              <div className="mt-6 flex flex-wrap gap-2">
                {tags.map((tag) => (
                  <span
                    key={tag}
                    className="rounded-md border border-white/10 bg-white/[0.025] px-3 py-1.5 text-[10px] font-medium text-[#B9B5D0]"
                  >
                    {tag}
                  </span>
                ))}
              </div>
            </article>
          ))}
        </div>

        <div className="mt-12 flex flex-wrap items-center justify-between gap-5 rounded-2xl border border-violet-400/20 bg-gradient-to-r from-violet-500/[0.10] to-indigo-500/[0.04] p-6 backdrop-blur-sm sm:p-8">
          <div className="flex items-center gap-4">
            <ShieldCheck size={30} className="shrink-0 text-violet-300" />
            <div>
              <h3 className="text-sm font-semibold text-white">
                Built around your existing Python workflows
              </h3>
              <p className="mt-1 text-xs text-[#AAA8C0]">
                Register your code. Manage its execution. Retain visibility.
              </p>
            </div>
          </div>

          <a
            href="#features"
            className="inline-flex items-center gap-2 text-sm font-semibold text-violet-300 transition-colors hover:text-white"
          >
            Explore capabilities
            <ArrowRight size={16} />
          </a>
        </div>
      </div>
    </section>
  )
}
