
import type { ReactNode } from 'react'
import {
  ArrowLeft,
  ArrowRight,
  Boxes,
  CheckCircle2,
  Code2,
  Database,
  Eye,
  GitBranch,
  ShieldCheck,
  Workflow,
  Zap,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import Logo from '../ui/Logo'

interface AuthLayoutProps {
  title: string
  subtitle: string
  children: ReactNode
}

const workflowSteps = [
  {
    number: '01',
    title: 'Bring your pipeline',
    description: 'Register your Python ETL scripts',
    icon: Code2,
  },
  {
    number: '02',
    title: 'Execute your workflows',
    description: 'Run pipelines in an isolated environment',
    icon: Zap,
  },
  {
    number: '03',
    title: 'Understand every run',
    description: 'Explore execution history and outcomes',
    icon: Eye,
  },
]

export default function AuthLayout({
  title,
  subtitle,
  children,
}: AuthLayoutProps) {
  return (
    <main className="relative flex min-h-dvh items-center justify-center overflow-x-hidden bg-[#080817] px-4 py-4 sm:px-6">
      {/* Background atmosphere */}
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -left-40 -top-48 h-[520px] w-[520px] rounded-full bg-violet-700/[0.13] blur-[145px]" />
        <div className="absolute -bottom-48 -right-40 h-[560px] w-[560px] rounded-full bg-indigo-600/[0.12] blur-[150px]" />
        <div
          className="absolute inset-0 opacity-[0.10]"
          style={{
            backgroundImage:
              'linear-gradient(rgba(255,255,255,0.045) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.045) 1px, transparent 1px)',
            backgroundSize: '56px 56px',
            maskImage: 'linear-gradient(to bottom, black, transparent 90%)',
          }}
        />
      </div>

      <div className="relative z-10 mx-auto flex w-full max-w-[1120px] flex-col">
        {/* Header */}
        <header className="mb-3 flex shrink-0 items-center justify-between">
          <Link
            to="/"
            aria-label="DataPulse AI home"
            className="transition-opacity hover:opacity-80"
          >
            <Logo iconSize={34} />
          </Link>

          <Link
            to="/"
            className="group inline-flex items-center gap-2 rounded-lg px-3 py-2 text-xs font-medium text-[#9290A9] transition hover:bg-white/[0.04] hover:text-white"
          >
            <ArrowLeft
              size={14}
              className="transition-transform group-hover:-translate-x-1"
            />
            Back to home
          </Link>
        </header>

        {/* Main authentication card */}
        <div className="grid overflow-hidden rounded-[24px] border border-white/[0.09] bg-[#101020]/95 shadow-[0_30px_100px_rgba(0,0,0,0.5),0_0_55px_rgba(124,58,237,0.06)] backdrop-blur-2xl lg:min-h-[min(680px,calc(100dvh-100px))] lg:grid-cols-[1.02fr_0.98fr]">
          {/* Product story panel */}
          <section className="relative hidden flex-col justify-between overflow-hidden border-r border-white/[0.07] bg-gradient-to-br from-[#191632] via-[#151427] to-[#101020] p-8 xl:p-10 lg:flex">
            <div className="pointer-events-none absolute -right-28 top-10 h-80 w-80 rounded-full bg-violet-600/[0.15] blur-[100px]" />
            <div className="pointer-events-none absolute -bottom-32 -left-24 h-72 w-72 rounded-full bg-indigo-500/[0.12] blur-[100px]" />

            {/* Brand message */}
            <div className="relative">
              <div className="flex items-center gap-2">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-violet-300/20 bg-violet-400/[0.10] text-violet-300">
                  <Workflow size={20} />
                </div>
                <span className="text-xs font-semibold tracking-wide text-white">
                  DataPulse <span className="text-violet-300">AI</span>
                </span>
              </div>

              <div className="mt-8 inline-flex items-center gap-2 rounded-full border border-violet-300/20 bg-violet-400/[0.07] px-3 py-1.5">
                <span className="h-1.5 w-1.5 rounded-full bg-violet-400" />
                <span className="text-[9px] font-semibold uppercase tracking-[0.19em] text-violet-200">
                  Data operations workspace
                </span>
              </div>

              <h2 className="mt-5 max-w-md text-[36px] font-semibold leading-[1.13] tracking-[-0.045em] text-white xl:text-[42px]">
                From Python scripts
                <br />
                to <span className="bg-gradient-to-r from-violet-300 to-indigo-300 bg-clip-text text-transparent">pipeline clarity.</span>
              </h2>

              <p className="mt-4 max-w-[390px] text-[13px] leading-6 text-[#AAA8C0]">
                One workspace to bring your data pipelines together, manage
                executions and understand what happens across every run.
              </p>
            </div>

            {/* Pipeline workflow visual */}
            <div className="relative my-7 rounded-2xl border border-violet-300/[0.14] bg-[#0B0B1B]/75 p-5 shadow-[0_20px_55px_rgba(0,0,0,0.2)]">
              <div className="mb-5 flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <GitBranch size={15} className="text-violet-300" />
                  <span className="text-[11px] font-semibold text-white">
                    Your pipeline journey
                  </span>
                </div>
                <span className="rounded-md border border-white/[0.08] bg-white/[0.035] px-2 py-1 text-[9px] text-[#9290A9]">
                  Workflow overview
                </span>
              </div>

              <div className="space-y-0">
                {workflowSteps.map((step, index) => {
                  const Icon = step.icon

                  return (
                    <div key={step.number}>
                      <div className="flex items-center gap-3 rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
                        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-violet-300/15 bg-violet-400/[0.09] text-violet-300">
                          <Icon size={18} />
                        </div>

                        <div className="min-w-0 flex-1">
                          <div className="flex items-center gap-2">
                            <span className="font-mono text-[9px] text-violet-300/70">
                              {step.number}
                            </span>
                            <p className="text-[11px] font-semibold text-[#E8E5F4]">
                              {step.title}
                            </p>
                          </div>
                          <p className="mt-1 text-[10px] text-[#85829D]">
                            {step.description}
                          </p>
                        </div>

                        <CheckCircle2
                          size={15}
                          className="shrink-0 text-[#77758F]"
                        />
                      </div>

                      {index !== workflowSteps.length - 1 && (
                        <div className="ml-[31px] flex h-5 items-center">
                          <div className="h-full border-l border-dashed border-violet-400/30" />
                          <ArrowRight
                            size={11}
                            className="ml-1 text-violet-400/60"
                          />
                        </div>
                      )}
                    </div>
                  )
                })}
              </div>

              <p className="mt-4 border-t border-white/[0.07] pt-3 text-center text-[9px] text-[#77758F]">
                An overview of the DataPulse workflow
              </p>
            </div>

            {/* Product capabilities */}
            <div className="relative grid grid-cols-3 gap-3">
              <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
                <Code2 size={16} className="text-violet-300" />
                <p className="mt-2 text-[10px] font-semibold text-[#E4E1F1]">
                  Register
                </p>
                <p className="mt-1 text-[9px] text-[#85829D]">
                  Your scripts
                </p>
              </div>

              <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
                <Boxes size={16} className="text-indigo-300" />
                <p className="mt-2 text-[10px] font-semibold text-[#E4E1F1]">
                  Execute
                </p>
                <p className="mt-1 text-[9px] text-[#85829D]">
                  Your workflows
                </p>
              </div>

              <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
                <Database size={16} className="text-emerald-300" />
                <p className="mt-2 text-[10px] font-semibold text-[#E4E1F1]">
                  Monitor
                </p>
                <p className="mt-1 text-[9px] text-[#85829D]">
                  Every run
                </p>
              </div>
            </div>
          </section>

          {/* Form panel */}
          <section className="flex min-w-0 flex-col justify-center px-6 py-7 sm:px-10 sm:py-9 lg:px-10 xl:px-14">
            <div className="mx-auto w-full max-w-[410px]">
              {/* Mobile brand */}
              <div className="mb-6 flex items-center gap-2 lg:hidden">
                <div className="flex h-9 w-9 items-center justify-center rounded-xl border border-violet-300/20 bg-violet-400/10 text-violet-300">
                  <Workflow size={19} />
                </div>
                <span className="text-sm font-semibold tracking-tight text-white">
                  DataPulse <span className="text-violet-300">AI</span>
                </span>
              </div>

              <div className="mb-6">
                <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-violet-300">
                  Your workspace starts here
                </p>

                <h1 className="mt-2.5 text-[30px] font-semibold tracking-[-0.04em] text-white sm:text-[34px]">
                  {title}
                </h1>

                <p className="mt-2 max-w-sm text-[12px] leading-5 text-[#9290A9]">
                  {subtitle}
                </p>
              </div>

              {children}

              <div className="mt-6 border-t border-white/[0.07] pt-4">
                <div className="flex items-center justify-center gap-2 text-[10px] text-[#77758F]">
                  <ShieldCheck size={13} className="text-emerald-300/70" />
                  Protected access to your DataPulse workspace
                </div>

                <p className="mt-2 text-center text-[9px] text-[#626079]">
                  © {new Date().getFullYear()} DataPulse AI
                </p>
              </div>
            </div>
          </section>
        </div>

        <p className="mt-3 hidden text-center text-[9px] tracking-[0.16em] text-[#66637D] lg:block">
          YOUR PIPELINES · YOUR WORKSPACE · YOUR VISIBILITY
        </p>
      </div>
    </main>
  )
}
