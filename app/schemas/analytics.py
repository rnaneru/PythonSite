from decimal import Decimal

from pydantic import BaseModel, Field


class OverviewStats(BaseModel):
    """Общая статистика магазина (агрегаты COUNT / SUM / AVG / MIN / MAX)."""

    total_categories: int
    total_products: int
    total_users: int
    total_orders: int
    total_reviews: int
    total_stock: int
    low_stock_products: int
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    avg_price: Decimal | None = None
    avg_rating: float | None = None
    total_revenue: Decimal
    avg_order_value: Decimal


class CategoryStatsItem(BaseModel):
    """Строка GROUP BY по категориям."""

    category_id: int
    category_name: str
    product_count: int
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    avg_price: Decimal | None = None
    total_stock: int


class OrderStatusStatsItem(BaseModel):
    """Статистика заказов по статусам."""

    status: str
    order_count: int
    total_revenue: Decimal
    avg_order_value: Decimal


class TopProductItem(BaseModel):
    """Отчёт: топ товаров по выручке из позиций заказов."""

    rank: int
    product_id: int
    product_name: str
    category_name: str
    units_sold: int
    revenue: Decimal


class SalesByMonthItem(BaseModel):
    """Отчёт: продажи по месяцам."""

    month: str
    order_count: int
    units_sold: int
    revenue: Decimal
