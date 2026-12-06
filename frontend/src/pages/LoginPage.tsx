
import { useState, type FormEvent } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import {
  ArrowRight,
  Eye,
  EyeOff,
  LockKeyhole,
  Mail,
  ShieldCheck,
  Sparkles,
} from 'lucide-react'

import AuthLayout from '../components/auth/AuthLayout'
import { useAuth } from '../context/AuthContext'
import { ApiError } from '../services/api'

export default function LoginPage() {
  const { login, status, isAuthenticated } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const redirectTo =
    (location.state as { from?: { pathname?: string } } | null)?.from
      ?.pathname ?? '/app'

  if (status === 'initializing') {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#080817]">
        <div className="flex flex-col items-center gap-4">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-violet-300/20 bg-violet-500/10 text-violet-300">
            <Sparkles size={23} />
          </div>
          <p className="text-sm text-[#AAA8C0]">
            Restoring your workspace...
          </p>
        </div>
      </div>
    )
  }

  if (isAuthenticated) {
    return <Navigate to="/app" replace />
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setSubmitting(true)

    try {
      await login({
        email: email.trim(),
        password,
      })

      navigate(redirectTo, { replace: true })
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.detail
          : 'Unable to sign in. Please check your connection and try again.',
      )
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthLayout
      title="Welcome back"
      subtitle="Sign in to your account and pick up right where you left off."
    >
      <form onSubmit={handleSubmit} className="space-y-5">
        <div className="mb-7 flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-violet-300/15 bg-violet-400/[0.08] text-violet-300">
            <LockKeyhole size={15} />
          </div>
          <div>
            <p className="text-[11px] font-semibold text-[#E4E1F1]">
              Account sign in
            </p>
            <p className="mt-0.5 text-[10px] text-[#77758F]">
              Enter your registered credentials
            </p>
          </div>
        </div>

        {error && (
          <div
            role="alert"
            className="flex items-start gap-3 rounded-xl border border-rose-400/20 bg-rose-400/[0.07] px-4 py-3.5"
          >
            <div className="mt-0.5 h-2 w-2 shrink-0 rounded-full bg-rose-400" />
            <p className="text-xs leading-5 text-rose-300">{error}</p>
          </div>
        )}

        <div>
          <label
            htmlFor="email"
            className="mb-2.5 block text-xs font-semibold text-[#D0CCDF]"
          >
            Email address
          </label>

          <div className="group flex h-[54px] items-center gap-3 rounded-xl border border-white/[0.09] bg-[#0B0B19]/90 px-4 transition-all duration-200 focus-within:border-violet-400/60 focus-within:bg-violet-500/[0.035] focus-within:shadow-[0_0_0_3px_rgba(139,92,246,0.09)]">
            <Mail
              size={17}
              className="shrink-0 text-[#77758F] transition-colors group-focus-within:text-violet-300"
            />

            <input
              id="email"
              type="email"
              autoComplete="email"
              autoFocus
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="name@company.com"
              className="h-full w-full bg-transparent text-[13px] text-white outline-none placeholder:text-[#5F5C75]"
            />
          </div>
        </div>

        <div>
          <div className="mb-2.5 flex items-center justify-between">
            <label
              htmlFor="password"
              className="block text-xs font-semibold text-[#D0CCDF]"
            >
              Password
            </label>

            <Link
              to="/forgot-password"
              className="text-[11px] font-medium text-violet-300 transition hover:text-violet-200"
            >
              Forgot password?
            </Link>
          </div>

          <div className="group flex h-[54px] items-center gap-3 rounded-xl border border-white/[0.09] bg-[#0B0B19]/90 px-4 transition-all duration-200 focus-within:border-violet-400/60 focus-within:bg-violet-500/[0.035] focus-within:shadow-[0_0_0_3px_rgba(139,92,246,0.09)]">
            <LockKeyhole
              size={17}
              className="shrink-0 text-[#77758F] transition-colors group-focus-within:text-violet-300"
            />

            <input
              id="password"
              type={showPassword ? 'text' : 'password'}
              autoComplete="current-password"
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Enter your password"
              className="h-full w-full min-w-0 bg-transparent text-[13px] text-white outline-none placeholder:text-[#5F5C75]"
            />

            <button
              type="button"
              onClick={() => setShowPassword((visible) => !visible)}
              aria-label={showPassword ? 'Hide password' : 'Show password'}
              className="shrink-0 rounded-md p-1 text-[#77758F] transition hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-400/60"
            >
              {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
            </button>
          </div>
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="group relative mt-2 flex h-[54px] w-full items-center justify-center gap-2 overflow-hidden rounded-xl bg-gradient-to-r from-violet-600 via-violet-500 to-indigo-500 text-[13px] font-semibold text-white shadow-[0_8px_30px_rgba(124,58,237,0.22)] transition-all duration-200 hover:-translate-y-0.5 hover:shadow-[0_12px_35px_rgba(124,58,237,0.34)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-300/70 focus-visible:ring-offset-2 focus-visible:ring-offset-[#101020] disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0"
        >
          {submitting ? (
            <>
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />
              Signing you in...
            </>
          ) : (
            <>
              Sign in to DataPulse
              <ArrowRight
                size={16}
                className="transition-transform group-hover:translate-x-1"
              />
            </>
          )}
        </button>

        <div className="flex items-center justify-center gap-2 pt-1">
          <ShieldCheck size={13} className="text-emerald-300/70" />
          <span className="text-[10px] text-[#77758F]">
            Your workspace access is protected
          </span>
        </div>
      </form>

      <div className="mt-8 rounded-xl border border-white/[0.07] bg-white/[0.025] px-4 py-4 text-center">
        <p className="text-xs text-[#9290A9]">
          New to DataPulse AI?
        </p>

        <Link
          to="/register"
          className="mt-2 inline-flex items-center gap-1.5 text-xs font-semibold text-violet-300 transition hover:text-violet-200"
        >
          Create your account
          <ArrowRight size={13} />
        </Link>
      </div>
    </AuthLayout>
  )
}
