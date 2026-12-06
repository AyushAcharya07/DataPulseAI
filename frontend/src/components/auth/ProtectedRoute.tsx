
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { Activity } from 'lucide-react'

import { useAuth } from '../../context/AuthContext'

export default function ProtectedRoute() {
  const { status, isAuthenticated } = useAuth()
  const location = useLocation()

  if (status === 'initializing') {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#09091B]">
        <div className="flex flex-col items-center gap-4">
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-violet-400/20 bg-violet-500/10 text-violet-300">
            <Activity size={28} />
          </div>

          <div className="h-1.5 w-36 overflow-hidden rounded-full bg-white/10">
            <div className="h-full w-1/2 animate-pulse rounded-full bg-violet-400" />
          </div>

          <p className="text-xs text-[#9290A9]">
            Restoring your DataPulse session...
          </p>
        </div>
      </div>
    )
  }

  if (!isAuthenticated) {
    return (
      <Navigate
        to="/login"
        replace
        state={{ from: location }}
      />
    )
  }

  return <Outlet />
}
