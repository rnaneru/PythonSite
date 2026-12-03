import type {
  PageQuery,
  PaginatedResponse,
  Product,
  ProductInput,
} from '../types/models'
import { api, cleanParams } from './client'

export interface ProductQuery extends PageQuery {
  category_id?: number
  category_name?: string
  min_price?: number
  max_price?: number
  in_stock?: boolean
  created_after?: string
  created_before?: string
  search?: string
}

export const productsApi = {
  async list(params: ProductQuery = {}): Promise<PaginatedResponse<Product>> {
    const response = await api.get<PaginatedResponse<Product>>('/products/', {
      params: cleanParams(params),
    })
    return response.data
  },

  async get(id: number): Promise<Product> {
    const response = await api.get<Product>(`/products/${id}`)
    return response.data
  },

  async create(data: ProductInput): Promise<Product> {
    const response = await api.post<Product>('/products/', data)
    return response.data
  },

  async update(id: number, data: Partial<ProductInput>): Promise<Product> {
    const response = await api.patch<Product>(`/products/${id}`, data)
    return response.data
  },

  async remove(id: number): Promise<void> {
    await api.delete(`/products/${id}`)
  },
}
