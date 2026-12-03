import type {
  PageQuery,
  PaginatedResponse,
  User,
  UserInput,
} from '../types/models'
import { api, cleanParams } from './client'

/**
 * Задел под ПЗ 8: backend-эндпоинты пользователей появятся позже.
 * Типы и сигнатуры уже готовы для интеграции.
 */
export interface UserQuery extends PageQuery {
  search?: string
}

export const usersApi = {
  async list(params: UserQuery = {}): Promise<PaginatedResponse<User>> {
    const response = await api.get<PaginatedResponse<User>>('/users/', {
      params: cleanParams(params),
    })
    return response.data
  },

  async get(id: number): Promise<User> {
    const response = await api.get<User>(`/users/${id}`)
    return response.data
  },

  async create(data: UserInput): Promise<User> {
    const response = await api.post<User>('/users/', data)
    return response.data
  },

  async update(id: number, data: Partial<UserInput>): Promise<User> {
    const response = await api.patch<User>(`/users/${id}`, data)
    return response.data
  },

  async remove(id: number): Promise<void> {
    await api.delete(`/users/${id}`)
  },
}
