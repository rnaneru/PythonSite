# Практические занятия 9–10 — клиентская фильтрация и бизнес-логика

Проект магазина: **backend** (FastAPI + PostgreSQL + SQLAlchemy) и **frontend** (React + TypeScript + Vite).

## ПЗ 9 — клиентские фильтры, поиск, URL-состояние

Реализовано для списков **категорий**, **товаров**, **отзывов** (`frontend/src/pages/*`):

- поиск с debounce (500 мс, `hooks/useDebounce.ts`);
- фильтры в UI (select/числовые диапазоны/даты);
- синхронизация фильтров, сортировки и страницы с URL (`useSearchParams`) — ссылку можно открыть/поделиться;
- сброс пагинации на 1 при изменении фильтров;
- сортировка по кликам на заголовки колонок;
- chips активных фильтров (`components/common/ActiveFilters.tsx`) + очистка;
- индикатор загрузки, сообщение об ошибке с повтором, пустое состояние.

Примеры фильтров:
- товары: поиск, категория, наличие, цена от/до, дата создания от/до;
- категории: поиск, root_only, has_products, parent_id;
- отзывы: поиск, товар, оценка от/до, дата создания от/до.

## ПЗ 10 — бизнес-логика и транзакции

Добавлена бизнес-операция оформления заказа (backend):

- `POST /orders/checkout` — создаёт заказ атомарно:
  - валидация пользователя/позиций;
  - блокировка товаров `SELECT ... FOR UPDATE` (pessimistic locking);
  - проверка остатков;
  - создание `orders` + `order_items`;
  - списание `stock_quantity`;
  - `commit`; при ошибке — `rollback`.
- `POST /orders/{id}/cancel` — отмена заказа с проверкой перехода статуса и возвратом остатков (транзакционно).
- `PATCH /orders/{id}/status` — смена статуса с валидацией допустимых переходов.
- `GET /orders/` / `GET /orders/{id}` — список/детали.

Кастомные бизнес-ошибки: `BusinessError`, `InsufficientStockError`, `InvalidOrderStateError` (`app/exceptions.py`) с обработчиком в `app/main.py`.

Frontend: страница заказов подключена к API (список, фильтр по статусу/пользователю, оформление checkout, отмена).

## Запуск

Backend:

```powershell
cd "C:\main\учёба\5 семестр\РКСП\my_project"
.\venv\Scripts\activate
uvicorn app.main:app --reload
```

Frontend:

```powershell
cd "C:\main\учёба\5 семестр\РКСП\my_project\frontend"
npm install
npm run dev
```

- Frontend: `http://localhost:5173`
- Backend Swagger: `http://localhost:8000/docs`

## Проверка

```powershell
cd frontend
npm run build
```

```powershell
cd ..
.\venv\Scripts\python.exe -m compileall app
.\venv\Scripts\python.exe scripts/order_business_test.py  # нужен запущенный PostgreSQL
```

`npm run build` и `compileall` проходят. Тест бизнес-операции (`scripts/order_business_test.py`) требует доступную PostgreSQL из `.env`.
