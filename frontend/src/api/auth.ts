import type { AuthUser, LoginResponse } from '../types/auth'
import { api } from './client'

export const authApi = {
  async register(email: string, name: string, password: string): Promise<AuthUser> {
    const response = await api.post<AuthUser>('/auth/register', { email, name, password })
    return response.data
  },

  async login(email: string, password: string): Promise<LoginResponse> {
    const response = await api.post<LoginResponse>('/auth/login', { email, password })
    return response.data
  },

  async me(): Promise<AuthUser> {
    const response = await api.get<AuthUser>('/auth/me')
    return response.data
  },
}
