/** Аутентификация (ПЗ 13). */

export type Role = 'user' | 'manager' | 'admin'

export interface AuthUser {
  id: number
  email: string
  name: string
  role: Role
  is_active: boolean
  created_at: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: AuthUser
}
