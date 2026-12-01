# Практическое занятие 6 — фильтрация, поиск, JOIN, статистика и отчёты

Проект на **Python + FastAPI + PostgreSQL + SQLAlchemy**. Продолжение CRUD API из ПЗ 4 и пагинации/сортировки из ПЗ 5: добавлены серверные фильтры, регистронезависимый поиск, группировка и отчёты.

## Что сделано

### 1. Серверная фильтрация и поиск (GET-списки)

Все фильтры и поиск выполняются **в SQL**, порядок обработки: `filter → search → count → sort → paginate`.

| Сущность | Точные фильтры | Диапазоны | Фильтр по связи | Поиск (ILIKE, ≥2 поля) |
|---|---|---|---|---|
| `products` | `category_id`, `in_stock` | `min_price`, `max_price`, `created_after`, `created_before` | `category_name` (JOIN `categories`) | `name`, `description` |
| `categories` | `parent_id`, `root_only` | — | `has_products` (JOIN + `distinct()` / `~any()`) | `name`, `description` |
| `reviews` | `product_id`, `user_id` | `min_rating`, `max_rating`, `created_after`, `created_before` | `product_name` (JOIN `products`) | `comment`, `product.name` |

Общие параметры списков: `page`, `per_page`, `sort_by`, `sort_order` (из ПЗ 5 сохранены). Ответ:

```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "per_page": 10,
  "total_pages": 10
}
```

Пример: `GET /products/?category_id=2&min_price=1000&search=iPhone&sort_by=price&sort_order=desc&page=1&per_page=5`

Валидация: `min_price <= max_price`, `min_rating <= max_rating`, `created_after <= created_before`, `search` не короче 2 символов, `sort_by` из белого списка, `per_page <= 100`. Ошибки — единый формат `error_code` (`400` / `404` / `409`).

### 2. Статистика и отчёты

| Метод | Путь | Что делает |
|---|---|---|
| `GET` | `/stats/overview` | `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`: товары, остатки, цены, рейтинг, выручка |
| `GET` | `/stats/products-by-category?min_products=1` | `GROUP BY category` + `HAVING` |
| `GET` | `/stats/orders-by-status` | `GROUP BY status`, выручка и средний чек по статусам |
| `GET` | `/stats/top-products?limit=5` | Топ по выручке + оконная функция `RANK() OVER` |
| `GET` | `/stats/sales-by-month` | `date_trunc('month')` + `GROUP BY` |

**Важно:** сумма заказа не хранится в БД, а вычисляется как `SUM(OrderItem.unit_price × quantity)`.

### 3. Индексы и оптимизация

Индексы описаны в моделях и применены миграцией `migrations/006_filtering_indexes.sql`:

- `ix_products_name`, `ix_products_price`, `ix_categories_name`, `ix_reviews_rating` и др.;
- составные `idx_products_category_price`, `idx_reviews_product_rating`;
- `pg_trgm` + GIN-индекс `idx_products_name_trgm` для `ILIKE`;
- индексы по `order_items.orderid` / `productid` для JOIN и агрегации.

Применить: `.\\venv\\Scripts\\python.exe scripts\\create_indexes.py` (`IF NOT EXISTS`, можно повторять).  
Планы запросов: `.\\venv\\Scripts\\python.exe scripts\\explain_analyze.py`. На тестовых 15 товарах планировщик выбирает Seq Scan — это нормально; индексы начинают использоваться с ростом объёма данных.

## Запуск

```powershell
cd "C:\main\учёба\5 семестр\РКСП\my_project"
.\venv\Scripts\activate
uvicorn app.main:app --reload
```

Проверка: `http://localhost:8000/docs`, `http://localhost:8000/health`.

## Тестирование

### Postman

Коллекция: `postman/PythonSite_API.postman_collection.json` — CRUD, пагинация, группы **Filtering & search**, **Stats & reports**, **Validation & errors**. Переменная `baseUrl = http://localhost:8000`.

### Скрипты

```powershell
.\venv\Scripts\python.exe scripts\create_indexes.py
.\venv\Scripts\python.exe scripts\filter_search_test.py
.\venv\Scripts\python.exe scripts\smoke_test.py
.\venv\Scripts\python.exe scripts\error_cases_test.py
.\venv\Scripts\python.exe scripts\explain_analyze.py
.\venv\Scripts\python.exe scripts\generate_postman_collection.py
```
