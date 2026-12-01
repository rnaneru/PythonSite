"""Запросы агрегации и группировки. Вычисления всегда делает PostgreSQL."""

from decimal import Decimal
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.models.review import Review
from app.models.user import User

LOW_STOCK_THRESHOLD = 10


def _money(value) -> Optional[Decimal]:
    """Привести результат aggregate к деньгам с двумя знаками."""
    if value is None:
        return None
    return Decimal(str(value)).quantize(Decimal("0.01"))


def _order_totals(db: Session):
    """Сумма заказа = SUM(unit_price * quantity), а не сохранённое поле."""
    return (
        db.query(
            OrderItem.order_id.label("order_id"),
            func.sum(OrderItem.unit_price * OrderItem.quantity).label("order_total"),
        )
        .group_by(OrderItem.order_id)
        .subquery()
    )


def overview(db: Session) -> dict:
    counts = {
        "total_categories": db.query(func.count(Category.id)).scalar(),
        "total_products": db.query(func.count(Product.id)).scalar(),
        "total_users": db.query(func.count(User.id)).scalar(),
        "total_orders": db.query(func.count(Order.id)).scalar(),
        "total_reviews": db.query(func.count(Review.id)).scalar(),
    }

    price_stats = db.query(
        func.min(Product.price),
        func.max(Product.price),
        func.avg(Product.price),
        func.coalesce(func.sum(Product.stock_quantity), 0),
        func.count(Product.id).filter(Product.stock_quantity < LOW_STOCK_THRESHOLD),
    ).one()

    avg_rating = db.query(func.avg(Review.rating)).scalar()

    totals = _order_totals(db)
    revenue = db.query(func.coalesce(func.sum(totals.c.order_total), 0)).scalar()

    return {
        **counts,
        "min_price": _money(price_stats[0]),
        "max_price": _money(price_stats[1]),
        "avg_price": _money(price_stats[2]),
        "total_stock": int(price_stats[3]),
        "low_stock_products": int(price_stats[4]),
        "avg_rating": round(float(avg_rating), 2) if avg_rating is not None else None,
        "total_revenue": _money(revenue),
    }


def products_by_category(db: Session, min_products: int) -> list[dict]:
    """GROUP BY категория + HAVING с параметром min_products."""
    rows = (
        db.query(
            Category.id.label("category_id"),
            Category.name.label("category_name"),
            func.count(Product.id).label("product_count"),
            func.min(Product.price).label("min_price"),
            func.max(Product.price).label("max_price"),
            func.avg(Product.price).label("avg_price"),
            func.coalesce(func.sum(Product.stock_quantity), 0).label("total_stock"),
        )
        .outerjoin(Product, Product.category_id == Category.id)
        .group_by(Category.id, Category.name)
        .having(func.count(Product.id) >= min_products)
        .order_by(func.count(Product.id).desc(), Category.name)
        .all()
    )
    return [
        {
            "category_id": row.category_id,
            "category_name": row.category_name,
            "product_count": int(row.product_count),
            "min_price": _money(row.min_price),
            "max_price": _money(row.max_price),
            "avg_price": _money(row.avg_price),
            "total_stock": int(row.total_stock),
        }
        for row in rows
    ]


def orders_by_status(db: Session) -> list[dict]:
    """GROUP BY статус заказа; сумма берётся из позиций заказа."""
    totals = _order_totals(db)
    rows = (
        db.query(
            Order.status.label("status"),
            func.count(Order.id).label("order_count"),
            func.coalesce(func.sum(totals.c.order_total), 0).label("total_revenue"),
        )
        .outerjoin(totals, totals.c.order_id == Order.id)
        .group_by(Order.status)
        .order_by(func.count(Order.id).desc(), Order.status)
        .all()
    )
    return [
        {
            "status": row.status,
            "order_count": int(row.order_count),
            "total_revenue": _money(row.total_revenue),
        }
        for row in rows
    ]


def top_products(db: Session, limit: int) -> list[dict]:
    """Отчёт «Топ-N товаров по продажам» + оконная функция RANK()."""
    sales = (
        db.query(
            OrderItem.product_id.label("product_id"),
            func.sum(OrderItem.quantity).label("units_sold"),
            func.sum(OrderItem.unit_price * OrderItem.quantity).label("revenue"),
        )
        .group_by(OrderItem.product_id)
        .subquery()
    )
    rows = (
        db.query(
            Product.id.label("product_id"),
            Product.name.label("product_name"),
            Category.name.label("category_name"),
            sales.c.units_sold.label("units_sold"),
            sales.c.revenue.label("revenue"),
            func.rank().over(order_by=sales.c.revenue.desc()).label("rank"),
        )
        .join(sales, sales.c.product_id == Product.id)
        .join(Category, Product.category_id == Category.id)
        .order_by(sales.c.revenue.desc(), Product.id)
        .limit(limit)
        .all()
    )
    return [
        {
            "rank": int(row.rank),
            "product_id": row.product_id,
            "product_name": row.product_name,
            "category_name": row.category_name,
            "units_sold": int(row.units_sold),
            "revenue": _money(row.revenue),
        }
        for row in rows
    ]


def sales_by_month(db: Session) -> list[dict]:
    """Отчёт «Продажи по месяцам» через date_trunc + GROUP BY."""
    month = func.date_trunc("month", Order.created_at).label("month")
    rows = (
        db.query(
            month,
            func.count(Order.id).label("order_count"),
            func.coalesce(func.sum(OrderItem.quantity), 0).label("units_sold"),
            func.coalesce(
                func.sum(OrderItem.unit_price * OrderItem.quantity), 0
            ).label("revenue"),
        )
        .outerjoin(OrderItem, OrderItem.order_id == Order.id)
        .group_by(month)
        .order_by(month)
        .all()
    )
    return [
        {
            "month": row.month.strftime("%Y-%m"),
            "order_count": int(row.order_count),
            "units_sold": int(row.units_sold),
            "revenue": _money(row.revenue),
        }
        for row in rows
    ]
