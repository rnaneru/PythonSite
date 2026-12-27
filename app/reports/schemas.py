from decimal import Decimal

from pydantic import BaseModel


class KPISummary(BaseModel):
    """KPI-карточки дашборда за выбранный период."""

    total_revenue: Decimal
    total_orders: int
    avg_order: Decimal
    new_users: int
    period: str


class SalesChartPoint(BaseModel):
    """Точка временного ряда для графика продаж."""

    date: str
    total: Decimal


class CategorySalesItem(BaseModel):
    """Строка аналитического отчёта: продажи по категории."""

    category: str
    items_count: int
    total_quantity: int
    total_amount: Decimal
    avg_price: Decimal
