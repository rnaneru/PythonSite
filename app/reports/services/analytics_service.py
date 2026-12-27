"""Аналитический отчёт: продажи по категориям за период (GROUP BY)."""

from datetime import date, datetime, time, timedelta
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.exceptions import BadRequestError
from app.models.category import Category
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product

CANCELLED_STATUSES = {"Отменён", "cancelled"}


def _money(value) -> Decimal:
    if value is None:
        return Decimal("0.00")
    return Decimal(str(value)).quantize(Decimal("0.01"))


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def sales_by_category(self, date_from: date, date_to: date) -> list[dict]:
        if date_from > date_to:
            raise BadRequestError("date_from must be <= date_to", field="date_from")

        start = datetime.combine(date_from, time.min)
        # Граница включительно: учитываем заказы в течение всего дня date_to.
        end = datetime.combine(date_to + timedelta(days=1), time.min)

        rows = (
            self.db.query(
                Category.name.label("category"),
                func.count(OrderItem.id).label("items_count"),
                func.sum(OrderItem.quantity).label("total_quantity"),
                func.sum(OrderItem.unit_price * OrderItem.quantity).label("total_amount"),
                func.avg(OrderItem.unit_price).label("avg_price"),
            )
            .join(Product, Product.category_id == Category.id)
            .join(OrderItem, OrderItem.product_id == Product.id)
            .join(Order, Order.id == OrderItem.order_id)
            .filter(
                Order.created_at >= start,
                Order.created_at < end,
                Order.status.notin_(CANCELLED_STATUSES),
            )
            .group_by(Category.id, Category.name)
            .order_by(func.sum(OrderItem.unit_price * OrderItem.quantity).desc())
            .all()
        )
        return [
            {
                "category": row.category,
                "items_count": int(row.items_count),
                "total_quantity": int(row.total_quantity),
                "total_amount": _money(row.total_amount),
                "avg_price": _money(row.avg_price),
            }
            for row in rows
        ]
