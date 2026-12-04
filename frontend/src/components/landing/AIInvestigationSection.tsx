
import {
  BrainCircuit,
  CheckCircle2,
  CircleAlert,
  FileSearch,
  Lightbulb,
  Search,
  Sparkles,
} from 'lucide-react'

export default function AIInvestigationSection() {
  return (
    <section
      id="ai-investigation"
      className="relative isolate overflow-hidden bg-[#09091B] px-6 py-16 sm:px-10 lg:px-16 lg:py-24"
    >
      {/* Atmospheric violet lighting */}
      <div className="pointer-events-none absolute inset-0 -z-10">
        <div className="absolute -right-40 top-[5%] h-[550px] w-[550px] rounded-full bg-violet-700/[0.16] blur-[150px]" />
        <div className="absolute -left-48 top-[35%] h-[450px] w-[500px] rounded-full bg-indigo-600/[0.10] blur-[145px]" />
        <div className="absolute bottom-[-15%] right-[20%] h-[400px] w-[600px] rounded-full bg-purple-600/[0.12] blur-[150px]" />

        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_75%_45%,rgba(124,58,237,0.10),transparent_60%)]" />
      </div>

      {/* Layered flowing AI wave artwork */}
      <div className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
        <svg
          className="absolute inset-0 h-full w-full"
          viewBox="0 0 1600 1000"
          preserveAspectRatio="none"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <defs>
            <linearGradient id="aiWaveGradient" x1="0" y1="0" x2="1600" y2="0">
              <stop offset="0%" stopColor="#7C3AED" stopOpacity="0.02" />
              <stop offset="35%" stopColor="#A78BFA" stopOpacity="0.35" />
              <stop offset="70%" stopColor="#C084FC" stopOpacity="0.55" />
              <stop offset="100%" stopColor="#7C3AED" stopOpacity="0.06" />
            </linearGradient>

            <linearGradient id="aiWaveFill" x1="0" y1="0" x2="0" y2="1000">
              <stop offset="0%" stopColor="#7C3AED" stopOpacity="0.01" />
              <stop offset="100%" stopColor="#7C3AED" stopOpacity="0.10" />
            </linearGradient>

            <filter id="aiWaveGlow" x="-20%" y="-100%" width="140%" height="300%">
              <feGaussianBlur stdDeviation="9" />
            </filter>
          </defs>

          {/* Upper flowing curves */}
          <path
            d="M-100 180 C120 40 320 20 500 130 S790 290 970 170 S1300 0 1490 100 S1650 150 1720 80 L1720 370 C1500 430 1430 340 1270 300 S1000 270 820 390 S490 470 300 350 S50 270 -100 390 Z"
            fill="url(#aiWaveFill)"
          />

          <path
            d="M-100 180 C120 40 320 20 500 130 S790 290 970 170 S1300 0 1490 100 S1650 150 1720 80"
            stroke="url(#aiWaveGradient)"
            strokeWidth="2"
          />

          <path
            d="M-100 205 C120 65 320 45 500 155 S790 315 970 195 S1300 25 1490 125 S1650 175 1720 105"
            stroke="#A78BFA"
            strokeOpacity="0.12"
            strokeWidth="1.3"
          />

          {/* Glowing middle wave */}
          <path
            d="M-100 560 C150 420 310 430 500 530 S800 680 990 550 S1290 400 1470 500 S1630 560 1720 490"
            stroke="#A78BFA"
            strokeOpacity="0.20"
            strokeWidth="18"
            filter="url(#aiWaveGlow)"
          />

          <path
            d="M-100 560 C150 420 310 430 500 530 S800 680 990 550 S1290 400 1470 500 S1630 560 1720 490"
            stroke="url(#aiWaveGradient)"
            strokeWidth="2.5"
          />

          <path
            d="M-100 585 C150 445 310 455 500 555 S800 705 990 575 S1290 425 1470 525 S1630 585 1720 515"
            stroke="#C084FC"
            strokeOpacity="0.16"
            strokeWidth="1.3"
          />

          {/* Lower ambient curves */}
          <path
            d="M-100 870 C160 740 330 760 520 850 S820 970 1010 850 S1320 710 1500 800 S1650 850 1720 790"
            stroke="url(#aiWaveGradient)"
            strokeWidth="2"
          />

          <path
            d="M-100 895 C160 765 330 785 520 875 S820 995 1010 875 S1320 735 1500 825 S1650 875 1720 815"
            stroke="#8B5CF6"
            strokeOpacity="0.14"
            strokeWidth="1.2"
          />
        </svg>
      </div>

      <div className="relative mx-auto max-w-[1400px]">
        <div className="grid items-center gap-12 lg:grid-cols-[0.9fr_1.1fr] lg:gap-16">

          {/* Left: Explanation */}
          <div>
            <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-violet-400/25 bg-violet-500/10 px-4 py-2 text-xs font-semibold uppercase tracking-wider text-violet-300 shadow-[0_0_25px_rgba(139,92,246,0.10)]">
              <Sparkles size={15} />
              Intelligent investigation
            </div>

            <h2 className="text-4xl font-semibold leading-tight tracking-[-0.045em] text-white sm:text-5xl">
              Don't just detect failures.
              <br />
              <span className="gradient-text">Understand them.</span>
            </h2>

            <p className="mt-6 max-w-xl text-sm leading-7 text-[#AAA8C0] sm:text-base">
              The planned AI investigation layer will help teams move beyond
              error notifications by analysing execution logs, identifying
              potential root causes and suggesting corrective actions.
            </p>

            <div className="mt-8 space-y-5">
              {[
                'Analyse pipeline execution logs',
                'Identify likely failure causes',
                'Suggest actionable next steps',
              ].map((item) => (
                <div key={item} className="flex items-center gap-3">
                  <CheckCircle2 size={18} className="shrink-0 text-violet-400" />
                  <span className="text-sm text-[#D4D0E5]">{item}</span>
                </div>
              ))}
            </div>

            <div className="mt-9 inline-flex items-center gap-2 rounded-lg border border-amber-400/20 bg-amber-400/[0.06] px-4 py-3 text-xs font-medium text-amber-300">
              <Lightbulb size={16} />
              Planned product capability
            </div>
          </div>

          {/* Right: Conceptual investigation interface */}
          <div className="relative isolate">
            {/* Outer glow */}
            <div className="pointer-events-none absolute -inset-10 rounded-[3rem] bg-violet-600/[0.13] blur-[75px]" />
            <div className="pointer-events-none absolute -inset-4 rounded-[2.5rem] border border-violet-400/[0.08]" />

            <div className="relative overflow-hidden rounded-2xl border border-violet-300/25 bg-[#121329]/95 shadow-[0_25px_90px_rgba(76,29,149,0.22)] backdrop-blur-xl">
              {/* Preview top edge glow */}
              <div className="absolute left-[10%] right-[10%] top-0 h-px bg-gradient-to-r from-transparent via-violet-300/60 to-transparent" />

              <div className="flex items-center justify-between border-b border-white/[0.08] px-5 py-4">
                <div className="flex items-center gap-3">
                  <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-violet-400/20 bg-violet-500/15 text-violet-300">
                    <BrainCircuit size={20} />
                  </div>
                  <div>
                    <h3 className="text-sm font-semibold text-white">
                      AI Investigation
                    </h3>
                    <p className="mt-0.5 text-[10px] text-[#77758F]">
                      Conceptual interface preview
                    </p>
                  </div>
                </div>

                <span className="rounded-full border border-amber-400/20 bg-amber-400/[0.06] px-2.5 py-1 text-[9px] font-semibold text-amber-300">
                  Coming later
                </span>
              </div>

              <div className="space-y-4 p-5 sm:p-7">
                <div className="rounded-xl border border-rose-400/15 bg-rose-400/[0.05] p-4">
                  <div className="flex items-center gap-2 text-xs font-semibold text-rose-300">
                    <CircleAlert size={16} />
                    Example execution failure
                  </div>
                  <p className="mt-3 font-mono text-[11px] leading-6 text-[#C4C0DA]">
                    Pipeline: sales_analytics_etl
                    <br />
                    Status: FAILED
                    <br />
                    Error: Connection timeout
                  </p>
                </div>

                <div className="flex items-center gap-3 px-1">
                  <div className="h-px flex-1 bg-gradient-to-r from-transparent via-violet-400/40 to-transparent" />
                  <Search size={16} className="text-violet-300" />
                  <div className="h-px flex-1 bg-gradient-to-r from-transparent via-violet-400/40 to-transparent" />
                </div>

                <div className="rounded-xl border border-violet-400/20 bg-violet-500/[0.06] p-4">
                  <div className="flex items-center gap-2 text-xs font-semibold text-violet-200">
                    <FileSearch size={16} />
                    Potential investigation
                  </div>

                  <p className="mt-3 text-xs leading-6 text-[#C4C0DA]">
                    A future investigation engine could inspect the execution
                    logs and identify possible connectivity issues.
                  </p>

                  <div className="mt-4 border-t border-white/[0.08] pt-4">
                    <div className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-[#9290AE]">
                      Example suggested checks
                    </div>

                    <div className="space-y-2">
                      {[
                        'Verify database connectivity',
                        'Review connection timeout settings',
                        'Inspect database availability',
                      ].map((item) => (
                        <div
                          key={item}
                          className="flex items-center gap-2 text-[10px] text-[#D4D0E5]"
                        >
                          <CheckCircle2 size={13} className="shrink-0 text-violet-400" />
                          {item}
                        </div>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-2 rounded-lg border border-white/[0.07] bg-white/[0.025] px-4 py-3 text-[10px] text-[#77758F]">
                  <Sparkles size={14} className="text-violet-400" />
                  Illustrative scenario — no live AI analysis is running
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
