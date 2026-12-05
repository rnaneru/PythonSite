import type { Order, OrderCheckoutPayload, PageQuery, PaginatedResponse } from '../types/models'
import { api, cleanParams } from './client'

export interface OrderQuery extends PageQuery {
  user_id?: number
  status?: string
}

export const ordersApi = {
  async list(params: OrderQuery = {}): Promise<PaginatedResponse<Order>> {
    const response = await api.get<PaginatedResponse<Order>>('/orders/', { params: cleanParams(params) })
    return response.data
  },

  async get(id: number): Promise<Order> {
    const response = await api.get<Order>(`/orders/${id}`)
    return response.data
  },

  async checkout(data: OrderCheckoutPayload): Promise<Order> {
    const response = await api.post<Order>('/orders/checkout', data)
    return response.data
  },

  async cancel(id: number): Promise<Order> {
    const response = await api.post<Order>(`/orders/${id}/cancel`)
    return response.data
  },
}
