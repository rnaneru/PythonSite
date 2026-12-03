import type {
  CategoryStats,
  OrderStatusStats,
  OverviewStats,
  SalesByMonth,
  TopProduct,
} from '../types/stats'
import { api } from './client'

export const statsApi = {
  async overview(): Promise<OverviewStats> {
    const response = await api.get<OverviewStats>('/stats/overview')
    return response.data
  },

  async productsByCategory(minProducts = 1): Promise<CategoryStats[]> {
    const response = await api.get<CategoryStats[]>(
      '/stats/products-by-category',
      { params: { min_products: minProducts } },
    )
    return response.data
  },

  async ordersByStatus(): Promise<OrderStatusStats[]> {
    const response = await api.get<OrderStatusStats[]>('/stats/orders-by-status')
    return response.data
  },

  async topProducts(limit = 5): Promise<TopProduct[]> {
    const response = await api.get<TopProduct[]>('/stats/top-products', {
      params: { limit },
    })
    return response.data
  },

  async salesByMonth(): Promise<SalesByMonth[]> {
    const response = await api.get<SalesByMonth[]>('/stats/sales-by-month')
    return response.data
  },
}
