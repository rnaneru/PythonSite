"""KPI дашборда: выручка, заказы, средний чек, новые пользователи."""

from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.user import User
from app.repositories import analytics_repository

# Отменённые заказы не участвуют в выручке и продажах.
CANCELLED_STATUSES = {"Отменён", "cancelled"}
PERIOD_DAYS = {"day": 1, "week": 7, "month": 30, "year": 365}
ZERO = Decimal("0.00")


def _money(value) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"))


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def get_kpi_summary(self, period: str) -> dict:
        date_from = datetime.utcnow() - timedelta(days=PERIOD_DAYS[period])

        # Сумма заказа = SUM(unit_price * quantity): поле total_amount в БД не хранится.
        totals = (
            self.db.query(
                OrderItem.order_id.label("order_id"),
                func.sum(OrderItem.unit_price * OrderItem.quantity).label("order_total"),
            )
            .group_by(OrderItem.order_id)
            .subquery()
        )
        order_count, revenue = (
            self.db.query(
                func.count(Order.id),
                func.coalesce(func.sum(totals.c.order_total), 0),
            )
            .outerjoin(totals, totals.c.order_id == Order.id)
            .filter(
                Order.created_at >= date_from,
                Order.status.notin_(CANCELLED_STATUSES),
            )
            .one()
        )
        new_users = (
            self.db.query(func.count(User.id))
            .filter(User.created_at >= date_from)
            .scalar()
        )

        revenue = _money(revenue)
        return {
            "total_revenue": revenue,
            "total_orders": int(order_count),
            "avg_order": _money(revenue / order_count) if order_count else ZERO,
            "new_users": int(new_users),
            "period": period,
        }

    def get_sales_chart_data(self, period: str) -> list[dict]:
        """Временной ряд выручки: по дням (week/month) или по месяцам (year)."""
        date_from = datetime.utcnow() - timedelta(days=PERIOD_DAYS[period])
        if period == "year":
            bucket = func.date_trunc("month", Order.created_at).label("date")
            date_format = "%Y-%m"
        else:
            bucket = func.date(Order.created_at).label("date")
            date_format = "%Y-%m-%d"

        rows = (
            self.db.query(
                bucket,
                func.sum(OrderItem.unit_price * OrderItem.quantity).label("total"),
            )
            .join(OrderItem, OrderItem.order_id == Order.id)
            .filter(
                Order.created_at >= date_from,
                Order.status.notin_(CANCELLED_STATUSES),
            )
            .group_by(bucket)
            .order_by(bucket)
            .all()
        )
        return [
            {"date": row.date.strftime(date_format), "total": _money(row.total)}
            for row in rows
        ]

    def get_top_products(self, limit: int) -> list[dict]:
        # Отчёт «Топ-N товаров» с RANK() уже реализован в ПЗ 6 — переиспользуем.
        return analytics_repository.top_products(self.db, limit)
