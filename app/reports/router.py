"""HTTP-эндпоинты отчётов: дашборд, аналитика, экспорт, печатные формы."""

from datetime import date

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.dependencies import ROLE_MANAGER, require_role
from app.database import get_db
from app.reports.generators.csv_generator import CSVGenerator
from app.reports.generators.excel_generator import ExcelGenerator
from app.reports.schemas import CategorySalesItem, KPISummary, SalesChartPoint
from app.reports.services.analytics_service import AnalyticsService
from app.reports.services.dashboard_service import DashboardService
from app.reports.services.document_service import DocumentService
from app.schemas.analytics import TopProductItem

# Отчёты доступны manager и admin (ПЗ 13: RBAC).
router = APIRouter(
    prefix="/reports",
    tags=["reports"],
    dependencies=[Depends(require_role(ROLE_MANAGER))],
)

CATEGORY_HEADERS = ["category", "items_count", "total_quantity", "total_amount", "avg_price"]
EXCEL_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _csv_response(data: list[dict]) -> StreamingResponse:
    csv_file = CSVGenerator.generate(data, CATEGORY_HEADERS)
    return StreamingResponse(
        iter([csv_file.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=sales_by_category.csv"},
    )


def _excel_response(data: list[dict]) -> StreamingResponse:
    excel_file = ExcelGenerator.generate(data, CATEGORY_HEADERS, sheet_name="Продажи по категориям")
    return StreamingResponse(
        iter([excel_file.getvalue()]),
        media_type=EXCEL_MEDIA_TYPE,
        headers={"Content-Disposition": "attachment; filename=sales_by_category.xlsx"},
    )


@router.get("/dashboard/kpi", response_model=KPISummary)
def get_kpi_summary(
    period: str = Query(
        "month", pattern="^(day|week|month|year)$", description="Период KPI"
    ),
    db: Session = Depends(get_db),
):
    """KPI дашборда: выручка, количество заказов, средний чек, новые пользователи."""
    return DashboardService(db).get_kpi_summary(period)


@router.get("/dashboard/sales-chart", response_model=list[SalesChartPoint])
def get_sales_chart(
    period: str = Query(
        "month", pattern="^(week|month|year)$", description="Период графика"
    ),
    db: Session = Depends(get_db),
):
    """Временной ряд выручки для графика: по дням (week/month) или по месяцам (year)."""
    return DashboardService(db).get_sales_chart_data(period)


@router.get("/dashboard/top-products", response_model=list[TopProductItem])
def get_top_products(
    limit: int = Query(10, ge=1, le=50, description="Размер топа"),
    db: Session = Depends(get_db),
):
    """Топ-N товаров по выручке (переиспользует отчёт ПЗ 6 с RANK())."""
    return DashboardService(db).get_top_products(limit)


@router.get("/analytics/sales-by-category", response_model=list[CategorySalesItem])
def sales_by_category(
    date_from: date = Query(..., description="Начало периода (включительно)"),
    date_to: date = Query(..., description="Конец периода (включительно)"),
    db: Session = Depends(get_db),
):
    """Продажи по категориям за период: GROUP BY + COUNT / SUM / AVG."""
    return AnalyticsService(db).sales_by_category(date_from, date_to)


@router.get("/analytics/sales-by-category/csv")
def export_sales_csv(
    date_from: date = Query(...),
    date_to: date = Query(...),
    db: Session = Depends(get_db),
):
    """Экспорт отчёта в CSV (UTF-8 BOM для Excel)."""
    data = AnalyticsService(db).sales_by_category(date_from, date_to)
    return _csv_response(data)


@router.get("/analytics/sales-by-category/excel")
def export_sales_excel(
    date_from: date = Query(...),
    date_to: date = Query(...),
    db: Session = Depends(get_db),
):
    """Экспорт отчёта в Excel с форматированием."""
    data = AnalyticsService(db).sales_by_category(date_from, date_to)
    return _excel_response(data)


@router.get("/analytics/sales-by-category/export")
def export_sales(
    date_from: date = Query(...),
    date_to: date = Query(...),
    format: str = Query("json", pattern="^(json|csv|excel)$", description="Формат выгрузки"),
    db: Session = Depends(get_db),
):
    """Универсальный экспорт: json (по умолчанию), csv или excel."""
    data = AnalyticsService(db).sales_by_category(date_from, date_to)
    if format == "csv":
        return _csv_response(data)
    if format == "excel":
        return _excel_response(data)
    return data


@router.get("/documents/invoice/{order_id}/pdf")
def generate_invoice_pdf(order_id: int, db: Session = Depends(get_db)):
    """Печатная форма заказа: счёт в PDF. Нет заказа — 404."""
    pdf_file = DocumentService(db).generate_invoice_pdf(order_id)
    return StreamingResponse(
        iter([pdf_file.getvalue()]),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=invoice_{order_id}.pdf"},
    )
