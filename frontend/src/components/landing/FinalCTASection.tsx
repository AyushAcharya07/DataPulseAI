
import { ArrowRight } from 'lucide-react'
import Logo from '../ui/Logo'

function FinalCTASection() {
  return (
    <>
      <section
        id="get-started"
        className="relative isolate overflow-hidden border-t border-white/10 bg-[#0C0D20] px-6 py-14 sm:px-10 lg:px-16 lg:py-16"
      >
        {/* Ambient purple lighting */}
        <div className="pointer-events-none absolute inset-0 -z-10">
          <div className="absolute left-1/2 top-0 h-[420px] w-[650px] -translate-x-1/2 rounded-full bg-violet-600/[0.13] blur-[140px]" />
          <div className="absolute -right-40 bottom-0 h-[350px] w-[450px] rounded-full bg-indigo-600/[0.10] blur-[130px]" />
        </div>

        {/* Subtle flowing wave artwork */}
        <div className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
          <svg
            className="absolute inset-0 h-full w-full"
            viewBox="0 0 1600 850"
            preserveAspectRatio="none"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <defs>
              <linearGradient
                id="ctaWave"
                x1="0"
                y1="0"
                x2="1600"
                y2="0"
              >
                <stop offset="0%" stopColor="#7C3AED" stopOpacity="0.04" />
                <stop offset="50%" stopColor="#A78BFA" stopOpacity="0.40" />
                <stop offset="100%" stopColor="#7C3AED" stopOpacity="0.04" />
              </linearGradient>

              <filter id="ctaWaveGlow" x="-20%" y="-100%" width="140%" height="300%">
                <feGaussianBlur stdDeviation="8" />
              </filter>
            </defs>

            {/* Upper curves */}
            <path
              d="M-100 180 C160 40 330 60 510 155 S820 280 1000 160 S1330 20 1510 120 S1640 160 1720 100"
              stroke="url(#ctaWave)"
              strokeWidth="2"
            />

            <path
              d="M-100 205 C160 65 330 85 510 180 S820 305 1000 185 S1330 45 1510 145 S1640 185 1720 125"
              stroke="#8B5CF6"
              strokeOpacity="0.12"
              strokeWidth="1.2"
            />

            {/* Lower flowing wave */}
            <path
              d="M-100 650 C140 520 310 540 490 635 S800 760 980 645 S1280 500 1470 590 S1620 650 1720 580"
              stroke="#8B5CF6"
              strokeOpacity="0.15"
              strokeWidth="16"
              filter="url(#ctaWaveGlow)"
            />

            <path
              d="M-100 650 C140 520 310 540 490 635 S800 760 980 645 S1280 500 1470 590 S1620 650 1720 580"
              stroke="url(#ctaWave)"
              strokeWidth="2.2"
            />

            <path
              d="M-100 675 C140 545 310 565 490 660 S800 785 980 670 S1280 525 1470 615 S1620 675 1720 605"
              stroke="#A78BFA"
              strokeOpacity="0.12"
              strokeWidth="1.2"
            />
          </svg>
        </div>

        <div className="relative mx-auto max-w-[1400px]">
          {/* Main CTA panel */}
          <div className="relative flex flex-col items-center overflow-hidden rounded-3xl border border-violet-400/25 bg-gradient-to-br from-[#191633]/95 via-[#15142B]/95 to-[#101326]/95 px-6 py-12 text-center shadow-[0_20px_80px_rgba(76,29,149,0.14)] backdrop-blur-xl sm:px-12 sm:py-14 lg:py-16">

            {/* Panel lighting */}
            <div className="pointer-events-none absolute -left-20 -top-32 h-72 w-72 rounded-full bg-violet-500/[0.14] blur-[100px]" />
            <div className="pointer-events-none absolute -right-20 -bottom-32 h-72 w-72 rounded-full bg-indigo-500/[0.12] blur-[100px]" />

            {/* Top border glow */}
            <div className="pointer-events-none absolute left-[15%] right-[15%] top-0 h-px bg-gradient-to-r from-transparent via-violet-300/70 to-transparent" />

            <div className="relative flex h-12 w-12 items-center justify-center rounded-2xl border border-violet-400/25 bg-violet-500/15 text-violet-300 shadow-[0_0_30px_rgba(139,92,246,0.15)]">
              <ArrowRight size={22} />
            </div>

            <p className="relative mt-7 text-[11px] font-semibold uppercase tracking-[0.24em] text-violet-300 sm:text-xs">
              Your data workflow starts here
            </p>

            <h2 className="relative mx-auto mt-6 max-w-4xl text-3xl font-semibold leading-[1.2] tracking-tight text-white sm:text-4xl lg:text-[44px]">
              Take control of your data pipelines.
            </h2>

            <p className="relative mx-auto mt-7 max-w-2xl text-sm leading-8 text-slate-400 sm:text-base">
              Register, execute and monitor your Python data pipelines from one
              unified workspace. Built for visibility, reliability and control.
            </p>

            <a
              href="#platform"
              className="relative mt-12 inline-flex items-center gap-2 rounded-xl bg-violet-500 px-7 py-3.5 text-sm font-semibold text-white shadow-lg shadow-violet-950/40 transition duration-200 hover:-translate-y-0.5 hover:bg-violet-400 hover:shadow-[0_8px_30px_rgba(139,92,246,0.35)]"
            >
              Explore DataPulse AI
              <ArrowRight size={16} />
            </a>

            <p className="relative mt-12 text-xs leading-7 text-slate-500">
              Local-first development
              <span className="mx-2 text-violet-400">·</span>
              Open-source foundations
            </p>
          </div>
        </div>
      </section>

      {/* Footer */}


    <footer className="relative border-t border-white/[0.07] bg-[#09091B]">
    <div className="mx-auto max-w-[1700px] px-6 py-7 sm:px-10 lg:px-16">

        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">

        {/* Brand */}
        <div className="flex flex-col gap-2">
            <Logo iconSize={32} />
            <p className="text-xs text-slate-500">
            Bringing clarity to your data pipelines.
            </p>
        </div>

        {/* Navigation */}
        <nav className="flex flex-wrap items-center gap-x-7 gap-y-3 text-sm text-slate-400">
            <a href="#platform" className="transition-colors hover:text-violet-300">
            Platform
            </a>
            <a href="#features" className="transition-colors hover:text-violet-300">
            Features
            </a>
            <a href="#how-it-works" className="transition-colors hover:text-violet-300">
            How it works
            </a>
        </nav>

        {/* Open-source note */}
        <div className="flex items-center gap-2 text-xs text-slate-500">
            <span className="h-1.5 w-1.5 rounded-full bg-violet-400" />
            Built with open-source technologies
        </div>
        </div>

        <div className="mt-7 flex flex-col gap-2 border-t border-white/[0.07] pt-5 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
        <p>© 2026 DataPulse AI. All rights reserved.</p>
        <p>Designed for reliable data operations.</p>
        </div>

    </div>
    </footer>


    </>
  )
}

export default FinalCTASection
