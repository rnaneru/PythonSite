/** Ответы эндпоинтов /stats (ПЗ 6). */

export interface OverviewStats {
  total_categories: number
  total_products: number
  total_users: number
  total_orders: number
  total_reviews: number
  total_stock: number
  low_stock_products: number
  min_price: string | null
  max_price: string | null
  avg_price: string | null
  avg_rating: number | null
  total_revenue: string
  avg_order_value: string
}

export interface CategoryStats {
  category_id: number
  category_name: string
  product_count: number
  min_price: string | null
  max_price: string | null
  avg_price: string | null
  total_stock: number
}

export interface OrderStatusStats {
  status: string
  order_count: number
  total_revenue: string
  avg_order_value: string
}

export interface TopProduct {
  rank: number
  product_id: number
  product_name: string
  category_name: string
  units_sold: number
  revenue: string
}

export interface SalesByMonth {
  month: string
  order_count: number
  units_sold: number
  revenue: string
}
