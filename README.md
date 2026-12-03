# Практическое занятие 7 — инициализация Frontend (React + TypeScript)

Проект магазина: **backend на FastAPI** (`app/`) и новый **SPA-фронтенд** (`frontend/`) на React + TypeScript + Vite. На этом занятии создан фундамент интерфейса: маршрутизация, Layout, страницы-заготовки, библиотека UI-компонентов и типизированный API-клиент.

## Что сделано

### 1. Инициализация проекта

- Vite + React 19 + TypeScript.
- Установлены `react-router-dom` и `axios`.
- Структура папок: `api/`, `components/ui/`, `components/layout/`, `components/common/`, `pages/`, `types/`, `utils/`.
- Стилизация — **CSS Modules** (изоляция стилей компонентов).

### 2. Маршрутизация

`BrowserRouter` + `Routes` в `frontend/src/App.tsx`:

| Маршрут | Страница |
|---|---|
| `/` | Home |
| `/categories`, `/categories/new`, `/categories/:id/edit` | Категории |
| `/products`, `/products/new`, `/products/:id/edit` | Товары |
| `/reviews`, `/reviews/new`, `/reviews/:id/edit` | Отзывы |
| `/orders`, `/orders/new`, `/orders/:id/edit` | Заказы |
| `/users`, `/users/new`, `/users/:id/edit` | Пользователи |
| `/stats` | Статистика |
| `*` | NotFound (404) |

### 3. Layout и страницы

- `Layout` с хедером, навигацией (`NavLink`, подсветка активного раздела) и футером.
- `Home` — hero-блок, карточки разделов и стек проекта.
- `NotFound` — страница 404.
- Заготовки списков и форм для всех сущностей: таблица, шапка, кнопка создания, локально работающая форма.

### 4. UI-компоненты

| Компонент | Возможности |
|---|---|
| `Button` | варианты `primary`, `secondary`, `danger`, `ghost`, размеры, `isLoading` |
| `Input` | label, error, hint, обязательность, доступность (`aria-*`) |
| `Table<T>` | универсальная таблица, колонки с `render`, пустое состояние, загрузка |
| `Modal` | overlay, закрытие по Escape/клику, `aria-modal` |
| `Loader` | спиннер со статусом |

### 5. API-клиент (задел на ПЗ 8)

- `frontend/src/api/client.ts` — Axios с `baseURL`, таймаутом, интерсептором токена и приведением ошибок к `ApiError`.
- Типизированные методы: `categoriesApi`, `productsApi`, `reviewsApi`, `usersApi`, `statsApi`.
- Типы моделей и пагинации: `frontend/src/types/`.
- Dev-прокси Vite: `/api` → `http://127.0.0.1:8000`.

## Запуск

Backend (для интеграции на следующем занятии):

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

- Приложение: `http://localhost:5173`
- Backend Swagger: `http://localhost:8000/docs`

## Проверка

```powershell
cd frontend
npm run lint
npm run build
```

Обе команды проходят без ошибок. Маршруты `/`, `/products`, `/products/1/edit`, `/users/new`, `/stats`, `/unknown` отвечают `200` (SPA fallback).

## Следующее занятие

Подключение к API: загрузка списков с пагинацией, CRUD-формы, обработка ошибок и уведомления.
