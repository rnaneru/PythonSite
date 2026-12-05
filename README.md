# Практическое занятие 8 — интеграция Frontend с Backend API

Проект магазина: **backend на FastAPI** (`app/`) и **SPA-фронтенд** на React + TypeScript + Vite (`frontend/`). В этом занятии фронтенд подключён к реальному API: списки загружают данные, работают пагинация/сортировка/фильтры, формы выполняют CRUD, ошибки показываются пользователю.

## Что сделано

### 1. Axios-клиент и обработка ошибок

- `frontend/src/api/client.ts` — `axios.create` с `baseURL`, таймаутом, `Content-Type: application/json`.
- Request-интерсептор добавляет `Authorization: Bearer <token>` из `localStorage` (задел на авторизацию).
- `toApiError` нормализует ошибки Axios/сети в единый формат.
- `frontend/src/utils/apiErrorHandler.ts` — преобразует ответ API в понятное сообщение (400/401/403/404/409/422/500, ошибка сети).

### 2. API-сервисы и типы

- Типы моделей/пагинации: `frontend/src/types/models.ts`, `frontend/src/types/stats.ts`.
- Сервисы: `frontend/src/api/categories.ts`, `products.ts`, `reviews.ts`, `users.ts`, `stats.ts`.
- Методы: `list/get/create/update/remove` (для stats — отчётные эндпоинты).

### 3. CRUD-интерфейс (3 сущности)

Реализованы для **категорий**, **товаров**, **отзывов** (backend-эндпоинты есть):

| Сущность | Список | Фильтры/поиск | Сортировка | Форма создания/редактирования | Удаление |
|---|---|---|---|---|---|
| Категории | `/categories` | `search`, `root_only`, `has_products` | `id`, `name`, `parent_id` | `/categories/new`, `/categories/:id/edit` | с подтверждением |
| Товары | `/products` | `search`, `category_id`, `in_stock` | `id`, `name`, `price`, `stock_quantity` | `/products/new`, `/products/:id/edit` | с подтверждением |
| Отзывы | `/reviews` | `search`, `product_id`, `min_rating` | `id`, `product_id`, `rating`, `created_at` | `/reviews/new`, `/reviews/:id/edit` | с подтверждением |

Для списков: загрузка из API, пагинация (`page/per_page`), сортировка по заголовкам, поиск/фильтры, состояния loading/empty/error, кнопка «Повторить».  
Для форм: загрузка данных при редактировании, клиентская валидация, отправка в API, отображение ошибок API, редирект после успеха.

Страницы **Users/Orders** оставлены как заготовки (backend-эндпоинты для них в проекте не реализованы).

### 4. Уведомления

- `frontend/src/components/Notification/NotificationContext.tsx` — `NotificationProvider` + `useNotification()`.
- Toast-уведомления `success/error/info`, автоскрытие, закрытие вручную.
- Уведомления используются при create/update/delete и при ошибках загрузки статистики.

### 5. Статистика

Страница `/stats` загружает данные из `/stats/overview`, `/stats/top-products`, `/stats/products-by-category` и показывает карточки и таблицы.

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

Vite проксирует `/api` → `http://127.0.0.1:8000` (настройка в `frontend/vite.config.ts`).

## Проверка

```powershell
cd frontend
npm run lint
npm run build
```

Обе команды проходят (`lint` — с предупреждениями, `build` — успешно). Проверена интеграция с реальным backend: список/создание/обновление/удаление для категорий, товаров и отзывов, пагинация/сортировка/фильтры, уведомления об успехе и ошибках.
