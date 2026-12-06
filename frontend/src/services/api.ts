
import type {
  CurrentUserResponse,
  LoginRequest,
  LoginResponse,
  MessageResponse,
  RefreshResponse,
  RegisterRequest,
  RegisterResponse,
  ResetPasswordRequest,
} from '../types/auth'

import type {
  PipelineRecord,
  PipelineRegistrationPayload,
} from '../types/pipeline'

const API_BASE_URL = '/api/v1'

export class ApiError extends Error {
  status: number
  detail: string

  constructor(status: number, detail: string) {
    super(detail)
    this.name = 'ApiError'
    this.status = status
    this.detail = detail
  }
}

async function request<T>(
  endpoint: string,
  options: RequestInit = {},
  accessToken?: string,
  workspaceId?: string,
): Promise<T> {
  const headers = new Headers(options.headers)

  const isFormData =
    typeof FormData !== 'undefined' && options.body instanceof FormData

  if (options.body && !headers.has('Content-Type') && !isFormData) {
    headers.set('Content-Type', 'application/json')
  }

  if (accessToken) {
    headers.set('Authorization', `Bearer ${accessToken}`)
  }

  if (workspaceId) {
    headers.set('X-Workspace-ID', workspaceId)
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
    credentials: 'include',
  })

  if (!response.ok) {
    let detail = 'An unexpected error occurred.'

    try {
      const body = await response.json()
      detail =
        typeof body.detail === 'string'
          ? body.detail
          : JSON.stringify(body.detail ?? body)
    } catch {
      detail = response.statusText || detail
    }

    throw new ApiError(response.status, detail)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return (await response.json()) as T
}

export const authApi = {
  register(payload: RegisterRequest): Promise<RegisterResponse> {
    return request<RegisterResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  login(payload: LoginRequest): Promise<LoginResponse> {
    return request<LoginResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  forgotPassword(email: string): Promise<MessageResponse> {
    return request<MessageResponse>('/auth/forgot-password', {
      method: 'POST',
      body: JSON.stringify({ email }),
    })
  },

  resetPassword(payload: ResetPasswordRequest): Promise<MessageResponse> {
    return request<MessageResponse>('/auth/reset-password', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  refresh(csrfToken: string): Promise<RefreshResponse> {
    return request<RefreshResponse>('/auth/refresh', {
      method: 'POST',
      headers: {
        'X-CSRF-Token': csrfToken,
      },
    })
  },

  me(accessToken: string): Promise<CurrentUserResponse> {
    return request<CurrentUserResponse>(
      '/auth/me',
      { method: 'GET' },
      accessToken,
    )
  },

  logout(csrfToken: string): Promise<MessageResponse> {
    return request<MessageResponse>('/auth/logout', {
      method: 'POST',
      headers: {
        'X-CSRF-Token': csrfToken,
      },
    })
  },
}

export const pipelineApi = {
  list(
    accessToken: string,
    workspaceId: string,
  ): Promise<PipelineRecord[]> {
    return request<PipelineRecord[]>(
      '/pipelines/',
      { method: 'GET' },
      accessToken,
      workspaceId,
    )
  },

  register(
    payload: PipelineRegistrationPayload,
    accessToken: string,
    workspaceId: string,
  ): Promise<PipelineRecord> {
    const formData = new FormData()

    formData.append('pipeline_name', payload.pipeline_name)
    formData.append('script', payload.script)
    formData.append('configuration', JSON.stringify(payload.configuration))

    if (payload.description?.trim()) {
      formData.append('description', payload.description.trim())
    }

    if (payload.requirements) {
      formData.append('requirements', payload.requirements)
    }

    return request<PipelineRecord>(
      '/pipelines/',
      {
        method: 'POST',
        body: formData,
      },
      accessToken,
      workspaceId,
    )
  },
}
