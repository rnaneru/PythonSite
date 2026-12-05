/**
 * Типы соответствуют Pydantic-схемам backend.
 * Деньги (Decimal) FastAPI сериализует строкой, например "199.99".
 */

export interface Category {
  id: number
  name: string
  description: string | null
  parent_id: number | null
}

export interface CategoryInput {
  name: string
  description?: string | null
  parent_id?: number | null
}

export interface Product {
  id: number
  category_id: number
  name: string
  description: string | null
  price: string
  stock_quantity: number
  image_url: string | null
  created_at: string
}

export interface ProductInput {
  category_id: number
  name: string
  description?: string | null
  price: number
  stock_quantity?: number
  image_url?: string | null
}

export interface Review {
  id: number
  product_id: number
  user_id: number
  rating: number
  comment: string | null
  created_at: string
}

export interface ReviewInput {
  product_id: number
  user_id: number
  rating: number
  comment?: string | null
}

export interface User {
  id: number
  role_id: number
  name: string
  email: string
  phone: string | null
  created_at: string
}

export interface UserInput {
  name: string
  email: string
  phone?: string | null
  password: string
  role_id: number
}

export interface OrderItem {
  id: number
  order_id: number
  product_id: number
  quantity: number
  unit_price: string
}

export interface Order {
  id: number
  user_id: number
  status: string
  shipping_address: string
  created_at: string
  items: OrderItem[]
  total_amount: string
}

export interface OrderCheckoutItem {
  product_id: number
  quantity: number
}

export interface OrderCheckoutPayload {
  user_id: number
  shipping_address: string
  items: OrderCheckoutItem[]
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  per_page: number
  total_pages: number
}

export type SortOrder = 'asc' | 'desc'

export interface PageQuery {
  page?: number
  per_page?: number
  sort_by?: string
  sort_order?: SortOrder
}
