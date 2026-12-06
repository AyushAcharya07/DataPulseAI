
import { useState, type FormEvent } from 'react'
import { Link, Navigate } from 'react-router-dom'
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  KeyRound,
  Mail,
  ShieldCheck,
} from 'lucide-react'

import AuthLayout from '../components/auth/AuthLayout'
import { useAuth } from '../context/AuthContext'
import { ApiError, authApi } from '../services/api'

export default function ForgotPasswordPage() {
  const { status, isAuthenticated } = useAuth()

  const [email, setEmail] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [submitted, setSubmitted] = useState(false)

  if (status === 'initializing') {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#080817]">
        <div className="flex flex-col items-center gap-4">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-violet-300/20 bg-violet-500/10 text-violet-300">
            <KeyRound size={23} />
          </div>
          <p className="text-sm text-[#AAA8C0]">
            Checking your session...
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
      await authApi.forgotPassword(email.trim())
      setSubmitted(true)
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.detail
          : 'Unable to process your request. Please try again.',
      )
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthLayout
      title="Forgot password?"
      subtitle="No worries. Enter the email address associated with your DataPulse AI account."
    >
      {submitted ? (
        <div className="space-y-6">
          <div className="rounded-xl border border-emerald-400/20 bg-emerald-400/[0.07] p-5">
            <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl border border-emerald-300/20 bg-emerald-400/10 text-emerald-300">
              <CheckCircle2 size={22} />
            </div>

            <h2 className="text-sm font-semibold text-white">
              Check your recovery instructions
            </h2>

            <p className="mt-2 text-xs leading-6 text-[#AAA8C0]">
              {`If an account exists for ${email.trim()}, password reset instructions will be sent.`}
            </p>
          </div>

          <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] px-4 py-4">
            <p className="text-[11px] leading-5 text-[#9290A9]">
              For local development, the reset link is delivered through the
              configured local recovery mechanism. Check your development
              instructions if you do not receive an email.
            </p>
          </div>

          <Link
            to="/login"
            className="group flex h-[52px] w-full items-center justify-center gap-2 rounded-xl border border-white/[0.10] bg-white/[0.04] text-xs font-semibold text-[#E4E1F1] transition hover:border-violet-300/30 hover:bg-violet-500/[0.07]"
          >
            <ArrowLeft size={15} />
            Back to sign in
          </Link>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-5">
          <div className="mb-7 flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-violet-300/15 bg-violet-400/[0.08] text-violet-300">
              <KeyRound size={15} />
            </div>

            <div>
              <p className="text-[11px] font-semibold text-[#E4E1F1]">
                Account recovery
              </p>
              <p className="mt-0.5 text-[10px] text-[#77758F]">
                Securely recover your account access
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
              Registered email address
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
                maxLength={254}
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="name@company.com"
                className="h-full w-full bg-transparent text-[13px] text-white outline-none placeholder:text-[#5F5C75]"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={submitting || !email.trim()}
            className="group relative mt-2 flex h-[54px] w-full items-center justify-center gap-2 overflow-hidden rounded-xl bg-gradient-to-r from-violet-600 via-violet-500 to-indigo-500 text-[13px] font-semibold text-white shadow-[0_8px_30px_rgba(124,58,237,0.22)] transition-all duration-200 hover:-translate-y-0.5 hover:shadow-[0_12px_35px_rgba(124,58,237,0.34)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-300/70 focus-visible:ring-offset-2 focus-visible:ring-offset-[#101020] disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0"
          >
            {submitting ? (
              <>
                <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />
                Processing request...
              </>
            ) : (
              <>
                Send recovery instructions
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
              Your account recovery request is protected
            </span>
          </div>
        </form>
      )}

      {!submitted && (
        <div className="mt-8 rounded-xl border border-white/[0.07] bg-white/[0.025] px-4 py-4 text-center">
          <p className="text-xs text-[#9290A9]">
            Remembered your password?
          </p>

          <Link
            to="/login"
            className="mt-2 inline-flex items-center gap-1.5 text-xs font-semibold text-violet-300 transition hover:text-violet-200"
          >
            Back to sign in
            <ArrowRight size={13} />
          </Link>
        </div>
      )}
    </AuthLayout>
  )
}
