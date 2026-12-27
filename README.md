# Практическое занятие 12 — frontend для отчётов

Проект магазина: **backend** (FastAPI + PostgreSQL + SQLAlchemy) и **frontend** (React + TypeScript + Vite). В этом задании реализован клиентский модуль отчётов поверх API из ПЗ 11 (`/reports`): дашборд с KPI и графиком, аналитический отчёт с экспортом, скачивание PDF-счёта.

## Задание 1 — дашборд (`/dashboard`)

`frontend/src/pages/Dashboard/`:

- 4 KPI-карточки (`KPICard.tsx`): выручка, количество заказов, средний чек, новые пользователи;
- линейный график продаж на **Recharts** (`SalesChart.tsx`, `ResponsiveContainer` — адаптивная ширина);
- переключатель периода **неделя / месяц / год**, синхронизированный с URL (`?period=...`);
- топ-5 товаров по выручке (`TopProducts.tsx`);
- данные загружаются параллельно (`Promise.all`: kpi + sales-chart + top-products).

## Задание 2 — аналитический отчёт (`/reports/analytics`)

`frontend/src/pages/Reports/`:

- фильтры по датам (`ReportFilters.tsx`, date picker) + быстрые диапазоны «Последние 30 дней», «Текущий год»; даты в URL (`?date_from&date_to`);
- таблица «Продажи по категориям» (позиции, количество, сумма, средняя цена);
- кнопки экспорта **CSV / Excel** (`ExportButtons.tsx`): скачивание через Blob (`responseType: 'blob'` + `utils/download.ts`: createObjectURL → клик → revokeObjectURL).

## Задание 3 — PDF-счёт

- в списке заказов (`pages/Orders/OrdersList.tsx`) у каждой строки кнопка **«Счёт (PDF)»**: `GET /reports/documents/invoice/{id}/pdf` → скачивание `invoice_{id}.pdf`.

## Задание 4 — UX

- индикаторы загрузки (`Loader`, `Table isLoading`);
- ошибки: сообщение + кнопка «Повторить», уведомления (`NotificationContext`);
- пустые состояния: «Нет продаж за выбранный период», «Продаж пока нет»;
- форматирование денег и дат (`utils/formatters.ts`, `Intl` ru-RU).

## API-клиент

`frontend/src/api/reports.ts` — `reportsApi`: `kpi`, `salesChart`, `topProducts`, `salesByCategory`, `exportSalesCSV`, `exportSalesExcel`, `invoicePdf`. Типы ответов — `frontend/src/types/reports.ts` (деньги — строки, как сериализует FastAPI Decimal).

## Запуск (Linux)

Backend:

```bash
cd ~/Учёба/5\ семестр/РКСП/my_project
source .venv/bin/activate
uvicorn app.main:app --reload
```

Frontend (Node.js установлен через nvm):

```bash
source ~/.nvm/nvm.sh
nvm use --lts
cd frontend
npm install
npm run dev
```

- Frontend: `http://localhost:5173` (запросы `/api` проксируются Vite на `http://127.0.0.1:8000`);
- Backend Swagger: `http://localhost:8000/docs`;
- в `.env` backend должна быть задана `DATABASE_URL`.

## Проверка

```bash
cd frontend
npm run build   # tsc -b && vite build
npm run lint    # oxlint
```

С запущенными backend и frontend: открыть `/dashboard` (переключить периоды), `/reports/analytics` (выбрать даты, скачать CSV/Excel), `/orders` (скачать счёт PDF). Прокси проверяется запросом `curl "http://localhost:5173/api/reports/dashboard/kpi?period=month"`.
