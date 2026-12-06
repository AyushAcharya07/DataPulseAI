
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from 'react'

import { ApiError, authApi } from '../services/api'

import type {
  AuthSession,
  AuthStatus,
  AuthUser,
  AuthWorkspace,
  LoginRequest,
  RegisterRequest,
  Workspace,
} from '../types/auth'

interface AuthContextValue {
  session: AuthSession | null
  user: AuthUser | null
  workspaces: AuthWorkspace[]
  accessToken: string | null
  status: AuthStatus
  isAuthenticated: boolean
  login: (payload: LoginRequest) => Promise<void>
  register: (payload: RegisterRequest) => Promise<void>
  logout: () => Promise<void>
  refreshSession: () => Promise<boolean>
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined)

function getCsrfToken(): string | null {
  const cookie = document.cookie
    .split('; ')
    .find((item) => item.startsWith('datapulse_csrf='))

  if (!cookie) {
    return null
  }

  return decodeURIComponent(cookie.substring('datapulse_csrf='.length))
}

function normalizeWorkspaces(workspaces: Workspace[]): AuthWorkspace[] {
  return workspaces.map((workspace) => ({
    workspace_id: workspace.workspace_id,
    name: workspace.name,
    is_initial_workspace: workspace.is_initial_workspace,
    membership_id: workspace.membership_id,
    role: workspace.role,
    joined_at: workspace.joined_at,
    created_at: workspace.created_at,
  }))
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<AuthSession | null>(null)
  const [status, setStatus] = useState<AuthStatus>('initializing')

  const refreshPromise = useRef<Promise<string | null> | null>(null)

  const refreshAccessToken = useCallback((): Promise<string | null> => {
    if (refreshPromise.current) {
      return refreshPromise.current
    }

    const csrfToken = getCsrfToken()

    if (!csrfToken) {
      return Promise.resolve(null)
    }

    const refreshOperation = authApi
      .refresh(csrfToken)
      .then((response) => {
        return response.access_token
      })
      .catch(() => {
        return null
      })
      .finally(() => {
        refreshPromise.current = null
      })

    refreshPromise.current = refreshOperation

    return refreshOperation
  }, [])

  const refreshSession = useCallback(async (): Promise<boolean> => {
    const accessToken = await refreshAccessToken()

    if (!accessToken) {
      setSession(null)
      setStatus('unauthenticated')
      return false
    }

    try {
      const response = await authApi.me(accessToken)

      setSession({
        user: response.user,
        workspaces: normalizeWorkspaces(response.workspaces),
        accessToken,
      })

      setStatus('authenticated')
      return true
    } catch {
      setSession(null)
      setStatus('unauthenticated')
      return false
    }
  }, [refreshAccessToken])

  useEffect(() => {
    let active = true

    async function restoreSession() {
      const accessToken = await refreshAccessToken()

      if (!active) {
        return
      }

      if (!accessToken) {
        setSession(null)
        setStatus('unauthenticated')
        return
      }

      try {
        const response = await authApi.me(accessToken)

        if (!active) {
          return
        }

        setSession({
          user: response.user,
          workspaces: normalizeWorkspaces(response.workspaces),
          accessToken,
        })

        setStatus('authenticated')
      } catch {
        if (!active) {
          return
        }

        setSession(null)
        setStatus('unauthenticated')
      }
    }

    void restoreSession()

    return () => {
      active = false
    }
  }, [refreshAccessToken])

  const login = useCallback(async (payload: LoginRequest) => {
    const response = await authApi.login(payload)

    setSession({
      user: response.user,
      workspaces: normalizeWorkspaces(response.workspaces),
      accessToken: response.access_token,
    })

    setStatus('authenticated')
  }, [])

  const register = useCallback(async (payload: RegisterRequest) => {
    const response = await authApi.register(payload)

    const workspace: AuthWorkspace = {
      workspace_id: response.workspace.workspace_id,
      name: response.workspace.workspace_name,
      is_initial_workspace: response.workspace.is_initial_workspace,
      membership_id: response.workspace.membership_id,
      role: response.workspace.role,
      joined_at: response.workspace.joined_at,
      user_id: response.workspace.user_id,
    }

    setSession({
      user: response.user,
      workspaces: [workspace],
      accessToken: response.access_token,
    })

    setStatus('authenticated')
  }, [])

  const logout = useCallback(async () => {
    const csrfToken = getCsrfToken()

    try {
      if (csrfToken) {
        await authApi.logout(csrfToken)
      }
    } catch (error) {
      if (error instanceof ApiError && error.status !== 401) {
        throw error
      }
    } finally {
      setSession(null)
      setStatus('unauthenticated')
    }
  }, [])

  const value = useMemo<AuthContextValue>(
    () => ({
      session,
      user: session?.user ?? null,
      workspaces: session?.workspaces ?? [],
      accessToken: session?.accessToken ?? null,
      status,
      isAuthenticated: status === 'authenticated' && session !== null,
      login,
      register,
      logout,
      refreshSession,
    }),
    [session, status, login, register, logout, refreshSession],
  )

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}

// The hook is intentionally exported alongside AuthProvider.
// eslint-disable-next-line react-refresh/only-export-components
export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext)

  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider.')
  }

  return context
}
