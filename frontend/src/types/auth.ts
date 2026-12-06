
export interface AuthUser {
  user_id: string
  full_name: string
  email: string
  is_active: boolean
  email_verified_at: string | null
  created_at: string
  updated_at: string
}

export interface WorkspaceAssignment {
  membership_id: string
  workspace_id: string
  user_id: string
  role: string
  joined_at: string | null
  workspace_name: string
  is_initial_workspace: boolean
}

export interface Workspace {
  workspace_id: string
  name: string
  is_initial_workspace: boolean
  created_at: string
  membership_id: string
  role: string
  joined_at: string
}

export interface AuthWorkspace {
  workspace_id: string
  name: string
  is_initial_workspace: boolean
  membership_id: string
  role: string
  joined_at: string | null
  created_at?: string
  user_id?: string
}

export interface RegisterRequest {
  full_name: string
  email: string
  password: string
}

export interface LoginRequest {
  email: string
  password: string
}

export interface ForgotPasswordRequest {
  email: string
}

export interface ResetPasswordRequest {
  token: string
  new_password: string
}

export interface RegisterResponse {
  user: AuthUser
  workspace: WorkspaceAssignment
  access_token: string
  token_type: string
}

export interface LoginResponse {
  user: AuthUser
  workspaces: Workspace[]
  access_token: string
  token_type: string
}

export interface RefreshResponse {
  access_token: string
  token_type: string
}

export interface CurrentUserResponse {
  user: AuthUser
  workspaces: Workspace[]
}

export interface MessageResponse {
  message: string
}

export interface AuthSession {
  user: AuthUser
  workspaces: AuthWorkspace[]
  accessToken: string
}

export type AuthStatus =
  | 'initializing'
  | 'authenticated'
  | 'unauthenticated'
