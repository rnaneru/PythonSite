/** Ответы эндпоинтов /reports (ПЗ 11). Деньги — строки (Decimal). */

export type KPIPeriod = 'day' | 'week' | 'month' | 'year'
export type ChartPeriod = 'week' | 'month' | 'year'

export interface KPISummary {
  total_revenue: string
  total_orders: number
  avg_order: string
  new_users: number
  period: string
}

export interface SalesChartPoint {
  date: string
  total: string
}

export interface CategorySales {
  category: string
  items_count: number
  total_quantity: number
  total_amount: string
  avg_price: string
}
