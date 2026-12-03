import type {
  PageQuery,
  PaginatedResponse,
  Review,
  ReviewInput,
} from '../types/models'
import { api, cleanParams } from './client'

export interface ReviewQuery extends PageQuery {
  product_id?: number
  user_id?: number
  min_rating?: number
  max_rating?: number
  product_name?: string
  created_after?: string
  created_before?: string
  search?: string
}

export const reviewsApi = {
  async list(params: ReviewQuery = {}): Promise<PaginatedResponse<Review>> {
    const response = await api.get<PaginatedResponse<Review>>('/reviews/', {
      params: cleanParams(params),
    })
    return response.data
  },

  async get(id: number): Promise<Review> {
    const response = await api.get<Review>(`/reviews/${id}`)
    return response.data
  },

  async create(data: ReviewInput): Promise<Review> {
    const response = await api.post<Review>('/reviews/', data)
    return response.data
  },

  async update(id: number, data: Partial<ReviewInput>): Promise<Review> {
    const response = await api.patch<Review>(`/reviews/${id}`, data)
    return response.data
  },

  async remove(id: number): Promise<void> {
    await api.delete(`/reviews/${id}`)
  },
}
