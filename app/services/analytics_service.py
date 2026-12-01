"""Слой бизнес-логики для статистики и отчётов."""

from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories import analytics_repository as analytics_repo

ZERO = Decimal("0.00")


def _avg(total: Decimal, count: int) -> Decimal:
    if not count:
        return ZERO
    return (total / count).quantize(Decimal("0.01"))


def get_overview(db: Session) -> dict:
    data = analytics_repo.overview(db)
    revenue = data["total_revenue"] or ZERO
    data["avg_order_value"] = _avg(revenue, data["total_orders"])
    return data


def get_products_by_category(db: Session, min_products: int) -> list[dict]:
    return analytics_repo.products_by_category(db, min_products)


def get_orders_by_status(db: Session) -> list[dict]:
    rows = analytics_repo.orders_by_status(db)
    return [
        {
            **row,
            "avg_order_value": _avg(row["total_revenue"], row["order_count"]),
        }
        for row in rows
    ]


def get_top_products(db: Session, limit: int) -> list[dict]:
    return analytics_repo.top_products(db, limit)


def get_sales_by_month(db: Session) -> list[dict]:
    return analytics_repo.sales_by_month(db)
