# Практическое занятие 3 — backend-приложение интернет-магазина

Проект на **Python + FastAPI + PostgreSQL + SQLAlchemy**. Структура создана по слайду 4 презентации, модели — по ER-диаграмме из ПЗ 2.

## Что сделано

### Задание 1 — структура проекта и подключение к БД
- Создана рекомендуемая структура `app/` с пакетами `models`, `schemas`, `routers`, `services`.
- Создано виртуальное окружение `venv/`.
- Зависимости зафиксированы в `requirements.txt`.
- Создан `.env` с `DATABASE_URL`.
- Настроены `app/config.py`, `app/database.py` (`engine`, `SessionLocal`, `Base`, `get_db`).
- Точка входа `app/main.py` запускает приложение и проверяет соединение с БД через `/health`.

### Задание 2 — модели данных
Созданы модели для всех 7 сущностей ER-диаграммы:

| Модель | Таблица |
|---|---|
| `Role` | `roles` |
| `User` | `users` |
| `Category` | `categories` |
| `Product` | `products` |
| `Order` | `orders` |
| `OrderItem` | `order_items` |
| `Review` | `reviews` |

Соблюдены связи из ПЗ 2: `1:N`, самопересекающаяся связь категорий, `ForeignKey` + `relationship(..., back_populates=...)`. Для денег используется `Numeric(10, 2)`, для обязательных полей — `nullable=False`. Все модели импортированы в `main.py` до `Base.metadata.create_all()`.

## Запуск

```powershell
.\venv\Scripts\activate
pip install -r requirements.txt

uvicorn app.main:app --reload
```

Проверка:

- `http://localhost:8000/` → `{"message": "API is running"}`
- `http://localhost:8000/health` → `{"status": "ok", "database": "ok"}`
- `http://localhost:8000/docs` → Swagger UI

Для проверки таблиц в pgAdmin/DBeaver используйте `sql/check_tables.sql`.

## База данных

Используется существующая БД `shopDB` в контейнере Docker `my-postgres`:

```
DATABASE_URL=postgresql+psycopg2://postgres:pwd@localhost:5432/shopDB
```

`create_all()` создаёт только отсутствующие таблицы. В продакшене вместо него нужны миграции Alembic.
