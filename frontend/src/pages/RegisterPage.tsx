
import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import {
  ArrowRight,
  Eye,
  EyeOff,
  LockKeyhole,
  Mail,
  UserRound,
} from 'lucide-react'

import AuthLayout from '../components/auth/AuthLayout'
import { useAuth } from '../context/AuthContext'
import { ApiError } from '../services/api'

export default function RegisterPage() {
  const { register, status, isAuthenticated } = useAuth()
  const navigate = useNavigate()

  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  if (status === 'initializing') {
    return (
      <div className="flex min-h-dvh items-center justify-center bg-[#080817]">
        <p className="text-sm text-[#AAA8C0]">
          Restoring your workspace...
        </p>
      </div>
    )
  }

  if (isAuthenticated) {
    return <Navigate to="/app" replace />
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')

    if (password !== confirmPassword) {
      setError('Passwords do not match.')
      return
    }

    setSubmitting(true)

    try {
      await register({
        full_name: fullName.trim(),
        email: email.trim(),
        password,
      })

      navigate('/app', { replace: true })
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.detail
          : 'Unable to create your account. Please try again.',
      )
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthLayout
      title="Create your account"
      subtitle="Set up your workspace and bring your data pipelines together."
    >
      <form onSubmit={handleSubmit} className="space-y-3.5">
        {error && (
          <div
            role="alert"
            className="flex items-start gap-3 rounded-xl border border-rose-400/20 bg-rose-400/[0.07] px-4 py-3"
          >
            <div className="mt-1 h-2 w-2 shrink-0 rounded-full bg-rose-400" />
            <p className="text-xs leading-5 text-rose-300">{error}</p>
          </div>
        )}

        {/* Full name */}
        <div>
          <label
            htmlFor="fullName"
            className="mb-2 block text-[11px] font-semibold text-[#D0CCDF]"
          >
            Full name
          </label>

          <div className="group flex h-[46px] items-center gap-3 rounded-xl border border-white/[0.09] bg-[#0B0B19]/90 px-3.5 transition-all focus-within:border-violet-400/60 focus-within:bg-violet-500/[0.035] focus-within:shadow-[0_0_0_3px_rgba(139,92,246,0.08)]">
            <UserRound
              size={16}
              className="shrink-0 text-[#77758F] transition-colors group-focus-within:text-violet-300"
            />

            <input
              id="fullName"
              type="text"
              autoComplete="name"
              required
              maxLength={150}
              value={fullName}
              onChange={(event) => setFullName(event.target.value)}
              placeholder="Your full name"
              className="h-full w-full bg-transparent text-[12px] text-white outline-none placeholder:text-[#5F5C75]"
            />
          </div>
        </div>

        {/* Email */}
        <div>
          <label
            htmlFor="email"
            className="mb-2 block text-[11px] font-semibold text-[#D0CCDF]"
          >
            Email address
          </label>

          <div className="group flex h-[46px] items-center gap-3 rounded-xl border border-white/[0.09] bg-[#0B0B19]/90 px-3.5 transition-all focus-within:border-violet-400/60 focus-within:bg-violet-500/[0.035] focus-within:shadow-[0_0_0_3px_rgba(139,92,246,0.08)]">
            <Mail
              size={16}
              className="shrink-0 text-[#77758F] transition-colors group-focus-within:text-violet-300"
            />

            <input
              id="email"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="name@company.com"
              className="h-full w-full bg-transparent text-[12px] text-white outline-none placeholder:text-[#5F5C75]"
            />
          </div>
        </div>

        {/* Password */}
        <div>
          <label
            htmlFor="password"
            className="mb-2 block text-[11px] font-semibold text-[#D0CCDF]"
          >
            Password
          </label>

          <div className="group flex h-[46px] items-center gap-3 rounded-xl border border-white/[0.09] bg-[#0B0B19]/90 px-3.5 transition-all focus-within:border-violet-400/60 focus-within:bg-violet-500/[0.035] focus-within:shadow-[0_0_0_3px_rgba(139,92,246,0.08)]">
            <LockKeyhole
              size={16}
              className="shrink-0 text-[#77758F] transition-colors group-focus-within:text-violet-300"
            />

            <input
              id="password"
              type={showPassword ? 'text' : 'password'}
              autoComplete="new-password"
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Create a password"
              className="h-full w-full min-w-0 bg-transparent text-[12px] text-white outline-none placeholder:text-[#5F5C75]"
            />

            <button
              type="button"
              onClick={() => setShowPassword((visible) => !visible)}
              aria-label={showPassword ? 'Hide password' : 'Show password'}
              className="shrink-0 rounded-md p-1 text-[#77758F] transition hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-400/60"
            >
              {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
            </button>
          </div>
        </div>

        {/* Confirm password */}
        <div>
          <label
            htmlFor="confirmPassword"
            className="mb-2 block text-[11px] font-semibold text-[#D0CCDF]"
          >
            Confirm password
          </label>

          <div className="group flex h-[46px] items-center gap-3 rounded-xl border border-white/[0.09] bg-[#0B0B19]/90 px-3.5 transition-all focus-within:border-violet-400/60 focus-within:bg-violet-500/[0.035] focus-within:shadow-[0_0_0_3px_rgba(139,92,246,0.08)]">
            <LockKeyhole
              size={16}
              className="shrink-0 text-[#77758F] transition-colors group-focus-within:text-violet-300"
            />

            <input
              id="confirmPassword"
              type={showConfirmPassword ? 'text' : 'password'}
              autoComplete="new-password"
              required
              value={confirmPassword}
              onChange={(event) => setConfirmPassword(event.target.value)}
              placeholder="Re-enter your password"
              className="h-full w-full min-w-0 bg-transparent text-[12px] text-white outline-none placeholder:text-[#5F5C75]"
            />

            <button
              type="button"
              onClick={() =>
                setShowConfirmPassword((visible) => !visible)
              }
              aria-label={
                showConfirmPassword
                  ? 'Hide confirmation password'
                  : 'Show confirmation password'
              }
              className="shrink-0 rounded-md p-1 text-[#77758F] transition hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-400/60"
            >
              {showConfirmPassword ? (
                <EyeOff size={16} />
              ) : (
                <Eye size={16} />
              )}
            </button>
          </div>
        </div>

        {/* Submit */}
        <button
          type="submit"
          disabled={submitting}
          className="group mt-2 flex h-[48px] w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 via-violet-500 to-indigo-500 text-[12px] font-semibold text-white shadow-[0_8px_25px_rgba(124,58,237,0.22)] transition-all duration-200 hover:-translate-y-0.5 hover:shadow-[0_12px_30px_rgba(124,58,237,0.32)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-300/70 focus-visible:ring-offset-2 focus-visible:ring-offset-[#101020] disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0"
        >
          {submitting ? (
            <>
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />
              Creating your workspace...
            </>
          ) : (
            <>
              Create your account
              <ArrowRight
                size={15}
                className="transition-transform group-hover:translate-x-1"
              />
            </>
          )}
        </button>
      </form>

      {/* Sign in navigation */}
      <div className="mt-5 flex items-center justify-center gap-1.5 text-center">
        <span className="text-[11px] text-[#9290A9]">
          Already have an account?
        </span>

        <Link
          to="/login"
          className="inline-flex items-center gap-1 text-[11px] font-semibold text-violet-300 transition hover:text-violet-200"
        >
          Sign in
          <ArrowRight size={12} />
        </Link>
      </div>
    </AuthLayout>
  )
}
