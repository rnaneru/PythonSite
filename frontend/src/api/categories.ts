import type {
  Category,
  CategoryInput,
  PageQuery,
  PaginatedResponse,
} from '../types/models'
import { api, cleanParams } from './client'

export interface CategoryQuery extends PageQuery {
  parent_id?: number
  root_only?: boolean
  has_products?: boolean
  search?: string
}

export const categoriesApi = {
  async list(params: CategoryQuery = {}): Promise<PaginatedResponse<Category>> {
    const response = await api.get<PaginatedResponse<Category>>('/categories/', {
      params: cleanParams(params),
    })
    return response.data
  },

  async get(id: number): Promise<Category> {
    const response = await api.get<Category>(`/categories/${id}`)
    return response.data
  },

  async create(data: CategoryInput): Promise<Category> {
    const response = await api.post<Category>('/categories/', data)
    return response.data
  },

  async update(id: number, data: Partial<CategoryInput>): Promise<Category> {
    const response = await api.patch<Category>(`/categories/${id}`, data)
    return response.data
  },

  async remove(id: number): Promise<void> {
    await api.delete(`/categories/${id}`)
  },
}
