# Практическое занятие 4 — CRUD API

Проект на **Python + FastAPI + PostgreSQL + SQLAlchemy**. Реализован CRUD API для интернет-магазина.

## Что сделано

Полный CRUD для **3 сущностей**: `categories`, `products`, `reviews`.

### Архитектура

```
Router (Controller) → Service (бизнес-логика) → Repository (SQLAlchemy) → БД
```

- `app/routers/` — HTTP-эндпоинты, статус-коды, docstrings для Swagger.
- `app/services/` — проверки существования, защита от циклов, обработка `IntegrityError`.
- `app/repositories/` — `CRUDRepository` + специализированные репозитории.
- `app/schemas/` — Pydantic v2: `Create` / `Update` / `Response`.

### Эндпоинты

Для каждого ресурса `entity ∈ {categories, products, reviews}`:

| Метод | Путь | Статус |
|---|---|---|
| `POST` | `/{entity}/` | `201 Created` |
| `GET` | `/{entity}/?skip=0&limit=10` | `200 OK` |
| `GET` | `/{entity}/{id}` | `200 OK` / `404` |
| `PUT` | `/{entity}/{id}` | `200 OK` / `404` |
| `PATCH` | `/{entity}/{id}` | `200 OK` / `404` |
| `DELETE` | `/{entity}/{id}` | `204 No Content` / `404` |

Дополнительные фильтры:
- `GET /products/?category_id=1`
- `GET /reviews/?product_id=1`

Ошибки валидации Pydantic возвращаются как `400 Bad Request` (вместо стандартного `422`).

### Валидация и проверки

- Ответы не содержат паролей и хэшей.
- `price > 0`, `stock_quantity >= 0`, `rating` от 1 до 5.
- Проверка существования `category_id`, `product_id`, `user_id`.
- Категория не может быть своим родителем; исключаются циклы в иерархии.
- Удаление категории с товарами и товара из заказа → `400`.
- Пагинация `skip` / `limit` на всех списках.

## Запуск

В активированном виртуальном окружении:

```powershell
uvicorn app.main:app --reload
```

Проверка:

- `http://localhost:8000/` → `{"message": "API is running"}`
- `http://localhost:8000/health` → `{"status": "ok", "database": "ok"}`
- `http://localhost:8000/docs` → Swagger UI
- `http://localhost:8000/redoc` → ReDoc

## Тестирование

### Postman

Коллекция: `postman/PythonSite_API.postman_collection.json`

В ней 18 запросов (по 6 на каждую сущность) с тестами статус-кодов и сохранением созданных ID в переменные коллекции. Импортируйте файл в Postman — переменная `baseUrl` уже равна `http://localhost:8000`.

### Скрипты

```powershell
.\venv\Scripts\python.exe scripts\smoke_test.py        # все CRUD-эндпоинты
.\venv\Scripts\python.exe scripts\error_cases_test.py  # 400/404 и конфликты FK
.\venv\Scripts\python.exe scripts\generate_postman_collection.py  # регенерация коллекции
```
