
import { useState, type FormEvent } from 'react'
import {
  AlertCircle,
  ArrowLeft,
  CheckCircle2,
  Eye,
  EyeOff,
  KeyRound,
  LoaderCircle,
  LockKeyhole,
} from 'lucide-react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'

import AuthLayout from '../components/auth/AuthLayout'
import { ApiError, authApi } from '../services/api'

export default function ResetPasswordPage() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()

  const token = searchParams.get('token')?.trim() ?? ''

  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [isSuccessful, setIsSuccessful] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')

    if (!token) {
      setError(
        'This password reset link is missing its token. Please request a new link.',
      )
      return
    }

    if (password.length < 12 || password.length > 128) {
      setError('Your password must contain between 12 and 128 characters.')
      return
    }

    if (password !== confirmPassword) {
      setError('The passwords do not match. Please check and try again.')
      return
    }

    setIsSubmitting(true)

    try {
      await authApi.resetPassword({
        token,
        new_password: password,
      })

      setIsSuccessful(true)
    } catch (err) {
      if (err instanceof ApiError) {
        if (err.status === 400) {
          setError(
            'This password reset link is invalid, expired, or has already been used. Please request a new one.',
          )
        } else if (err.status === 422) {
          setError(
            'The password could not be accepted. Please check the requirements and try again.',
          )
        } else {
          setError(err.detail)
        }
      } else {
        setError(
          'We could not reset your password right now. Please try again.',
        )
      }
    } finally {
      setIsSubmitting(false)
    }
  }

  if (isSuccessful) {
    return (
      <AuthLayout
        title="Password updated"
        subtitle="Your DataPulse AI account is secured with your new password."
      >
        <div className="rounded-2xl border border-emerald-400/20 bg-emerald-400/[0.06] p-5">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-emerald-400/20 bg-emerald-400/10 text-emerald-300">
            <CheckCircle2 size={25} />
          </div>

          <h2 className="mt-5 text-lg font-semibold text-white">
            You're all set!
          </h2>

          <p className="mt-2 text-sm leading-6 text-[#AAA8C0]">
            Your password has been changed successfully. Sign in using your
            new password to continue to your workspace.
          </p>

          <button
            type="button"
            onClick={() => navigate('/login', { replace: true })}
            className="mt-6 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-950/30 transition hover:brightness-110 focus:outline-none focus:ring-2 focus:ring-violet-400 focus:ring-offset-2 focus:ring-offset-[#101020]"
          >
            Continue to sign in
            <ArrowLeft size={15} className="rotate-180" />
          </button>
        </div>
      </AuthLayout>
    )
  }

  return (
    <AuthLayout
      title="Create a new password"
      subtitle="Choose a strong password to secure your DataPulse AI account."
    >
      {!token && (
        <div
          role="alert"
          className="mb-6 flex gap-3 rounded-xl border border-amber-400/20 bg-amber-400/[0.06] p-4"
        >
          <AlertCircle
            size={18}
            className="mt-0.5 shrink-0 text-amber-300"
          />
          <div>
            <p className="text-sm font-medium text-amber-200">
              Reset link unavailable
            </p>
            <p className="mt-1 text-xs leading-5 text-[#AAA8C0]">
              This link does not contain a reset token. Request a new password
              reset email to continue.
            </p>
            <Link
              to="/forgot-password"
              className="mt-2 inline-block text-xs font-semibold text-violet-300 transition hover:text-violet-200"
            >
              Request a new link
            </Link>
          </div>
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="mb-5 flex gap-3 rounded-xl border border-rose-400/20 bg-rose-400/[0.06] p-3.5"
        >
          <AlertCircle
            size={17}
            className="mt-0.5 shrink-0 text-rose-300"
          />
          <p className="text-xs leading-5 text-rose-200">{error}</p>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-5">
        <div>
          <label
            htmlFor="new-password"
            className="mb-2 block text-xs font-medium text-[#D7D4E5]"
          >
            New password
          </label>

          <div className="relative">
            <LockKeyhole
              size={16}
              className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-[#77758F]"
            />

            <input
              id="new-password"
              type={showPassword ? 'text' : 'password'}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Enter your new password"
              autoComplete="new-password"
              minLength={12}
              maxLength={128}
              required
              disabled={!token || isSubmitting}
              className="w-full rounded-xl border border-white/[0.09] bg-[#0B0B19] py-3.5 pl-11 pr-12 text-sm text-white outline-none transition placeholder:text-[#626079] focus:border-violet-400/50 focus:ring-2 focus:ring-violet-500/10 disabled:cursor-not-allowed disabled:opacity-50"
            />

            <button
              type="button"
              onClick={() => setShowPassword((current) => !current)}
              aria-label={showPassword ? 'Hide password' : 'Show password'}
              className="absolute right-3 top-1/2 -translate-y-1/2 rounded-lg p-1.5 text-[#77758F] transition hover:text-white"
            >
              {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
            </button>
          </div>
          <p className="mt-2 text-[10px] text-[#77758F]">
            Use between 12 and 128 characters.
          </p>
        </div>

        <div>
          <label
            htmlFor="confirm-password"
            className="mb-2 block text-xs font-medium text-[#D7D4E5]"
          >
            Confirm new password
          </label>

          <div className="relative">
            <KeyRound
              size={16}
              className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-[#77758F]"
            />

            <input
              id="confirm-password"
              type={showConfirmPassword ? 'text' : 'password'}
              value={confirmPassword}
              onChange={(event) => setConfirmPassword(event.target.value)}
              placeholder="Re-enter your new password"
              autoComplete="new-password"
              maxLength={128}
              required
              disabled={!token || isSubmitting}
              className="w-full rounded-xl border border-white/[0.09] bg-[#0B0B19] py-3.5 pl-11 pr-12 text-sm text-white outline-none transition placeholder:text-[#626079] focus:border-violet-400/50 focus:ring-2 focus:ring-violet-500/10 disabled:cursor-not-allowed disabled:opacity-50"
            />

            <button
              type="button"
              onClick={() =>
                setShowConfirmPassword((current) => !current)
              }
              aria-label={
                showConfirmPassword
                  ? 'Hide confirm password'
                  : 'Show confirm password'
              }
              className="absolute right-3 top-1/2 -translate-y-1/2 rounded-lg p-1.5 text-[#77758F] transition hover:text-white"
            >
              {showConfirmPassword ? (
                <EyeOff size={17} />
              ) : (
                <Eye size={17} />
              )}
            </button>
          </div>
        </div>

        <button
          type="submit"
          disabled={!token || isSubmitting}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-5 py-3.5 text-sm font-semibold text-white shadow-lg shadow-violet-950/30 transition hover:brightness-110 focus:outline-none focus:ring-2 focus:ring-violet-400 focus:ring-offset-2 focus:ring-offset-[#101020] disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isSubmitting ? (
            <>
              <LoaderCircle size={17} className="animate-spin" />
              Updating password...
            </>
          ) : (
            <>
              <LockKeyhole size={16} />
              Reset password
            </>
          )}
        </button>
      </form>

      <div className="mt-6 border-t border-white/[0.07] pt-5">
        <Link
          to="/login"
          className="group flex items-center justify-center gap-2 text-xs font-medium text-[#9290A9] transition hover:text-white"
        >
          <ArrowLeft
            size={14}
            className="transition-transform group-hover:-translate-x-1"
          />
          Back to sign in
        </Link>
      </div>
    </AuthLayout>
  )
}
