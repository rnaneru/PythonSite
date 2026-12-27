"""Статистика и отчёты (агрегаты, GROUP BY, HAVING, оконные функции)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import ROLE_MANAGER, require_role
from app.database import get_db
from app.schemas.analytics import (
    CategoryStatsItem,
    OverviewStats,
    OrderStatusStatsItem,
    SalesByMonthItem,
    TopProductItem,
)
from app.services import analytics_service

# Статистика доступна manager и admin (ПЗ 13: RBAC).
router = APIRouter(
    prefix="/stats",
    tags=["stats"],
    dependencies=[Depends(require_role(ROLE_MANAGER))],
)


@router.get("/overview", response_model=OverviewStats)
def overview(db: Session = Depends(get_db)):
    """Общая статистика: COUNT, SUM, AVG, MIN, MAX.

    Выручка считается из OrderItem.unit_price × quantity.
    """
    return analytics_service.get_overview(db)


@router.get("/products-by-category", response_model=list[CategoryStatsItem])
def products_by_category(
    min_products: int = Query(1, ge=0, description="HAVING count(products) >= N"),
    db: Session = Depends(get_db),
):
    """Группировка товаров по категориям (GROUP BY + HAVING)."""
    return analytics_service.get_products_by_category(db, min_products)


@router.get("/orders-by-status", response_model=list[OrderStatusStatsItem])
def orders_by_status(db: Session = Depends(get_db)):
    """Статистика заказов по статусам (GROUP BY status)."""
    return analytics_service.get_orders_by_status(db)


@router.get("/top-products", response_model=list[TopProductItem])
def top_products(
    limit: int = Query(5, ge=1, le=20, description="Размер топа"),
    db: Session = Depends(get_db),
):
    """Отчёт «Топ товаров по выручке» с ранжированием через RANK() OVER."""
    return analytics_service.get_top_products(db, limit)


@router.get("/sales-by-month", response_model=list[SalesByMonthItem])
def sales_by_month(db: Session = Depends(get_db)):
    """Отчёт «Продажи по месяцам» (date_trunc + GROUP BY)."""
    return analytics_service.get_sales_by_month(db)
