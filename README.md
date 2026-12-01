# Практическое занятие 5 — пагинация, сортировка, обработка ошибок

Проект на **Python + FastAPI + PostgreSQL + SQLAlchemy**. Улучшен CRUD API из ПЗ 4: добавлены пагинация, динамическая сортировка, метаданные и единый формат ошибок.

## Что сделано

### 1. Пагинация и сортировка (GET-списки)

Для сущностей `categories`, `products`, `reviews`:

- `page` (по умолчанию `1`, `>= 1`)
- `per_page` (по умолчанию `10`, от `1` до `100`)
- `sort_by` — только из белого списка полей сущности
- `sort_order` — `asc` или `desc`

Ответ списка возвращается с метаданными:

```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "per_page": 10,
  "total_pages": 10
}
```

Пример: `GET /products/?page=1&per_page=5&sort_by=name&sort_order=desc`

### 2. Единый формат ошибок

Кастомные исключения: `NotFoundError`, `ConflictError`, `BadRequestError` (`app/exceptions.py`).  
Глобальные обработчики в `app/main.py` возвращают единый формат:

```json
{
  "detail": "...",
  "error_code": "NOT_FOUND",
  "entity": "Product",
  "id": 999
}
```

Коды: `VALIDATION_ERROR` (400), `NOT_FOUND` (404), `CONFLICT` (409), `BAD_REQUEST` (400).  
Ошибки валидации Pydantic также возвращаются как `400` с `error_code=VALIDATION_ERROR`.

### 3. Валидация

- Белый список полей сортировки в сервисах (`ALLOWED_SORT_FIELDS`).
- `per_page` ограничен сверху (`le=100`).
- `sort_order` проверяется паттерном `^(asc|desc)$`.
- Pydantic-поля: `price > 0`, `stock_quantity >= 0`, `rating` 1–5, ограничения длины строк.

## Эндпоинты

Для `categories`, `products`, `reviews` доступны CRUD-операции. Списки:

| Метод | Путь | Описание |
|---|---|---|
| `GET` | `/categories/?page=&per_page=&sort_by=&sort_order=` | Категории с пагинацией/сортировкой |
| `GET` | `/products/?page=&per_page=&sort_by=&sort_order=&category_id=` | Товары + фильтр по категории |
| `GET` | `/reviews/?page=&per_page=&sort_by=&sort_order=&product_id=` | Отзывы + фильтр по товару |

## Запуск

```powershell
cd "C:\main\учёба\5 семестр\РКСП\my_project"
.\venv\Scripts\activate
uvicorn app.main:app --reload
```

Проверка:
- `http://localhost:8000/docs` — Swagger UI
- `http://localhost:8000/health` — проверка БД

## Тестирование

### Postman

Коллекция: `postman/PythonSite_API.postman_collection.json`  
Импорт в Postman, `baseUrl = http://localhost:8000`. Есть тесты на метаданные пагинации и ошибки (400/404).

### Скрипты

```powershell
.\venv\Scripts\python.exe scripts\smoke_test.py
.\venv\Scripts\python.exe scripts\error_cases_test.py
.\venv\Scripts\python.exe scripts\generate_postman_collection.py
```
