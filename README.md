# Практическое занятие 11 — отчёты и аналитика

Проект магазина: **backend** (FastAPI + PostgreSQL + SQLAlchemy). В этом задании добавлен модуль отчётов `app/reports/`: KPI-дашборд, аналитический отчёт с GROUP BY, экспорт CSV/Excel и печатная форма (PDF-счёт). Frontend для отчётов — следующее занятие (ПЗ 12).

## Задание 1 — KPI для дашборда

- `GET /reports/dashboard/kpi?period=day|week|month|year` — выручка, количество заказов, средний чек, новые пользователи за период;
- `GET /reports/dashboard/sales-chart?period=week|month|year` — временной ряд выручки: по дням (week/month) или по месяцам (year), формат `[{date, total}]`;
- `GET /reports/dashboard/top-products?limit=1..50` — топ товаров по выручке (переиспользует отчёт ПЗ 6 с `RANK() OVER`).

Пример ответа `/kpi?period=month`:

```json
{
  "total_revenue": "1872390.00",
  "total_orders": 18,
  "avg_order": "104021.67",
  "new_users": 3,
  "period": "month"
}
```

## Задание 2 — аналитический отчёт и экспорт

- `GET /reports/analytics/sales-by-category?date_from=YYYY-MM-DD&date_to=YYYY-MM-DD` — продажи по категориям: `GROUP BY` + `COUNT / SUM / AVG`, сортировка по сумме DESC;
- `GET /reports/analytics/sales-by-category/csv` — CSV с UTF-8 BOM (Excel корректно открывает кириллицу);
- `GET /reports/analytics/sales-by-category/excel` — Excel (xlsxwriter): форматирование заголовков, денежные форматы, автоширина колонок;
- `GET /reports/analytics/sales-by-category/export?format=json|csv|excel` — универсальный эндпоинт.

Файлы отдаются через `StreamingResponse` с `Content-Disposition: attachment`.

## Задание 3 — печатная форма (PDF)

- `GET /reports/documents/invoice/{order_id}/pdf` — счёт по заказу: HTML-шаблон (Jinja2) → PDF (WeasyPrint). Кириллица, таблица позиций, итог. Несуществующий заказ → 404 (`NOT_FOUND`).

## Структура модуля

```
app/reports/
├── router.py                  # HTTP-эндпоинты (/reports)
├── schemas.py                 # KPISummary, SalesChartPoint, CategorySalesItem
├── services/
│   ├── dashboard_service.py   # KPI, график продаж, топ товаров
│   ├── analytics_service.py   # продажи по категориям (GROUP BY)
│   └── document_service.py    # данные счёта
├── generators/
│   ├── csv_generator.py       # CSV (BOM)
│   ├── excel_generator.py     # Excel (xlsxwriter)
│   └── pdf_generator.py       # Jinja2 + WeasyPrint
└── templates/
    ├── invoice.html           # шаблон счёта
    └── styles.css             # стили для PDF
```

## Бизнес-правила отчётов

- выручка считается как `SUM(unit_price × quantity)` из `order_items` (поле `total_amount` в БД не хранится);
- отменённые заказы (`Отменён` / `cancelled`) не учитываются в выручке и продажах;
- конец периода включительно: заказы в течение всего дня `date_to` попадают в отчёт;
- ошибки — в едином формате проекта (`error_code`): неверный период → 400 `VALIDATION_ERROR`, `date_from > date_to` → 400 `BAD_REQUEST`, нет заказа → 404 `NOT_FOUND`.

## Индексы и EXPLAIN ANALYZE

- `migrations/007_reports_indexes.sql`: `idx_orders_created_at` (фильтры KPI/графика по периоду), `ix_users_createdat` (KPI «новые пользователи»); применяются через `scripts/create_indexes.py` вместе с индексами ПЗ 6;
- планы запросов отчётов выводит `scripts/reports_test.py` (EXPLAIN ANALYZE). На тестовом наборе (десятки заказов) планировщик выбирает Seq Scan — для маленьких таблиц это дешевле индекса; индексы рассчитаны на рост данных.

## Запуск (Linux)

```bash
cd ~/Учёба/5\ семестр/РКСП/my_project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- В `.env` должна быть задана `DATABASE_URL`, например `postgresql://postgres:<пароль>@localhost:5432/shopDB`;
- WeasyPrint требует системные библиотеки: `pango`, `cairo`, `gdk-pixbuf2`, `libffi` (Fedora: `sudo dnf install pango cairo gdk-pixbuf2 libffi`);
- Swagger: `http://localhost:8000/docs`.

## Проверка

```bash
.venv/bin/python -m compileall app
.venv/bin/python scripts/create_indexes.py
.venv/bin/python scripts/reports_test.py   # нужен запущенный PostgreSQL с данными
```

`reports_test.py` проверяет: KPI за все периоды и сходимость среднего чека, график и топ, сходимость суммы отчёта по категориям с прямым запросом, CSV (BOM), Excel (сигнатура PK), PDF (сигнатура %PDF), 404 на несуществующий заказ, отказ при `date_from > date_to`; печатает EXPLAIN ANALYZE. Данные для проверки создаются через `POST /orders/checkout`.

Postman: коллекция `postman/PythonSite_API.postman_collection.json`, группа **Reports (ПЗ 11)** (KPI, график, топ, отчёт, CSV/Excel/PDF, кейсы ошибок). Перегенерация: `.venv/bin/python scripts/generate_postman_collection.py`.
