"""
ПЗ 11: проверка модуля отчётов.

Проверяет:
- KPI дашборда за все периоды (выручка, заказы, средний чек, новые пользователи);
- временной ряд продаж и топ товаров;
- аналитический отчёт по категориям (сумма сходится с прямым запросом);
- экспорт CSV (BOM), Excel (сигнатура PK) и PDF-счёт (сигнатура %PDF);
- 404 на несуществующий заказ и ошибка на date_from > date_to;
- планы EXPLAIN ANALYZE для запросов отчётов.
"""

import os
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from sqlalchemy import func, text  # noqa: E402

from app.database import SessionLocal, engine  # noqa: E402
from app.exceptions import BadRequestError, NotFoundError  # noqa: E402
from app.models import Order, OrderItem  # noqa: E402
from app.reports.generators.csv_generator import CSVGenerator  # noqa: E402
from app.reports.generators.excel_generator import ExcelGenerator  # noqa: E402
from app.reports.router import CATEGORY_HEADERS  # noqa: E402
from app.reports.services.analytics_service import AnalyticsService  # noqa: E402
from app.reports.services.dashboard_service import DashboardService  # noqa: E402
from app.reports.services.document_service import DocumentService  # noqa: E402

DATE_FROM = date(2000, 1, 1)
DATE_TO = date(2100, 1, 1)


def main():
    db = SessionLocal()
    try:
        order = db.query(Order).order_by(Order.id.asc()).first()
        if order is None:
            raise SystemExit("Need at least one order in DB (run scripts/order_business_test.py)")
        order_id = order.id
        print(f"using order_id={order_id}")

        # 1) KPI за все периоды
        dashboard = DashboardService(db)
        for period in ("day", "week", "month", "year"):
            kpi = dashboard.get_kpi_summary(period)
            assert kpi["period"] == period
            assert kpi["total_orders"] >= 0 and kpi["new_users"] >= 0
            assert kpi["total_revenue"] >= 0
            if kpi["total_orders"]:
                expected_avg = (kpi["total_revenue"] / kpi["total_orders"]).quantize(Decimal("0.01"))
                assert kpi["avg_order"] == expected_avg
            print(f"kpi[{period}] ok: revenue={kpi['total_revenue']} orders={kpi['total_orders']} "
                  f"avg={kpi['avg_order']} new_users={kpi['new_users']}")

        # 2) График продаж и топ товаров
        for period in ("week", "month", "year"):
            points = dashboard.get_sales_chart_data(period)
            assert all({"date", "total"} <= set(p) for p in points)
            print(f"sales-chart[{period}] ok: {len(points)} points")
        top = dashboard.get_top_products(5)
        assert len(top) <= 5
        assert all("rank" in t and "revenue" in t for t in top)
        print(f"top-products ok: {len(top)} rows")

        # 3) Аналитический отчёт: сумма по категориям сходится с прямым запросом
        analytics = AnalyticsService(db)
        rows = analytics.sales_by_category(DATE_FROM, DATE_TO)
        assert all({"category", "items_count", "total_quantity", "total_amount", "avg_price"} <= set(r) for r in rows)
        expected = (
            db.query(func.coalesce(func.sum(OrderItem.unit_price * OrderItem.quantity), 0))
            .join(Order, Order.id == OrderItem.order_id)
            .filter(Order.status.notin_({"Отменён", "cancelled"}))
            .scalar()
        )
        actual = sum((r["total_amount"] for r in rows), Decimal("0.00"))
        assert actual == Decimal(str(expected)).quantize(Decimal("0.01")), (actual, expected)
        print(f"sales-by-category ok: {len(rows)} categories, total={actual}")

        try:
            analytics.sales_by_category(DATE_TO, DATE_FROM)
            raise SystemExit("ERROR: date_from > date_to should fail")
        except BadRequestError:
            print("invalid date range rejected ok")

        # 4) Экспорт CSV / Excel
        csv_text = CSVGenerator.generate(rows, CATEGORY_HEADERS).getvalue()
        assert csv_text.startswith("\ufeff"), "CSV must start with BOM"
        assert csv_text.splitlines()[0].lstrip("\ufeff") == ",".join(CATEGORY_HEADERS)
        print("csv export ok (BOM + headers)")

        excel_bytes = ExcelGenerator.generate(rows, CATEGORY_HEADERS).getvalue()
        assert excel_bytes[:2] == b"PK", "xlsx must be a zip container"
        print(f"excel export ok ({len(excel_bytes)} bytes)")

        # 5) PDF-счёт
        pdf_bytes = DocumentService(db).generate_invoice_pdf(order_id).getvalue()
        assert pdf_bytes[:4] == b"%PDF", "invoice must be a PDF"
        print(f"invoice pdf ok ({len(pdf_bytes)} bytes)")

        try:
            DocumentService(db).generate_invoice_pdf(999999999)
            raise SystemExit("ERROR: missing order should fail")
        except NotFoundError:
            print("missing order -> NotFoundError ok")
    finally:
        db.close()

    # 6) EXPLAIN ANALYZE для запросов отчётов
    queries = {
        "KPI: заказы за период": """
            EXPLAIN ANALYZE
            SELECT COUNT(o.orderid), COALESCE(SUM(t.order_total), 0)
            FROM orders o
            LEFT JOIN (
                SELECT orderid, SUM(unitprice * quantity) AS order_total
                FROM order_items GROUP BY orderid
            ) t ON t.orderid = o.orderid
            WHERE o.createdat >= NOW() - INTERVAL '30 days'
              AND o.status NOT IN ('Отменён', 'cancelled')
        """,
        "Отчёт: продажи по категориям": """
            EXPLAIN ANALYZE
            SELECT c.name, COUNT(oi.orderitemid), SUM(oi.quantity),
                   SUM(oi.unitprice * oi.quantity), AVG(oi.unitprice)
            FROM categories c
            JOIN products p ON p.categoryid = c.categoryid
            JOIN order_items oi ON oi.productid = p.productid
            JOIN orders o ON o.orderid = oi.orderid
            WHERE o.createdat >= '2000-01-01' AND o.createdat < '2100-01-01'
              AND o.status NOT IN ('Отменён', 'cancelled')
            GROUP BY c.categoryid, c.name
            ORDER BY SUM(oi.unitprice * oi.quantity) DESC
        """,
    }
    with engine.connect() as connection:
        for title, sql in queries.items():
            print(f"\n=== EXPLAIN ANALYZE: {title} ===")
            for (line,) in connection.execute(text(sql)).fetchall():
                print(line)

    print("\nALL REPORTS TESTS PASSED")


if __name__ == "__main__":
    main()
