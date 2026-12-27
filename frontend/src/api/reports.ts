import type { CategorySales, ChartPeriod, KPIPeriod, KPISummary, SalesChartPoint } from '../types/reports'
import type { TopProduct } from '../types/stats'
import { api } from './client'

export const reportsApi = {
  async kpi(period: KPIPeriod = 'month'): Promise<KPISummary> {
    const response = await api.get<KPISummary>('/reports/dashboard/kpi', { params: { period } })
    return response.data
  },

  async salesChart(period: ChartPeriod = 'month'): Promise<SalesChartPoint[]> {
    const response = await api.get<SalesChartPoint[]>('/reports/dashboard/sales-chart', { params: { period } })
    return response.data
  },

  async topProducts(limit = 10): Promise<TopProduct[]> {
    const response = await api.get<TopProduct[]>('/reports/dashboard/top-products', { params: { limit } })
    return response.data
  },

  async salesByCategory(dateFrom: string, dateTo: string): Promise<CategorySales[]> {
    const response = await api.get<CategorySales[]>('/reports/analytics/sales-by-category', {
      params: { date_from: dateFrom, date_to: dateTo },
    })
    return response.data
  },

  async exportSalesCSV(dateFrom: string, dateTo: string): Promise<Blob> {
    const response = await api.get<Blob>('/reports/analytics/sales-by-category/csv', {
      params: { date_from: dateFrom, date_to: dateTo },
      responseType: 'blob',
    })
    return response.data
  },

  async exportSalesExcel(dateFrom: string, dateTo: string): Promise<Blob> {
    const response = await api.get<Blob>('/reports/analytics/sales-by-category/excel', {
      params: { date_from: dateFrom, date_to: dateTo },
      responseType: 'blob',
    })
    return response.data
  },

  async invoicePdf(orderId: number): Promise<Blob> {
    const response = await api.get<Blob>(`/reports/documents/invoice/${orderId}/pdf`, { responseType: 'blob' })
    return response.data
  },
}
