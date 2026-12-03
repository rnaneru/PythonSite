# Shop Admin — Frontend

SPA для backend API магазина: **React 19 + TypeScript + Vite + React Router + Axios**.

## Запуск

```powershell
cd "C:\main\учёба\5 семестр\РКСП\my_project\frontend"
npm install
npm run dev
```

Открыть `http://localhost:5173`.

Backend FastAPI должен быть запущен на `http://127.0.0.1:8000` — Vite проксирует `/api` на него (см. `vite.config.ts`).

## Скрипты

| Команда | Назначение |
|---|---|
| `npm run dev` | Dev-сервер с HMR |
| `npm run build` | Проверка TypeScript + production-сборка |
| `npm run lint` | Oxlint |
| `npm run preview` | Предпросмотр собранного приложения |

## Структура

```
src/
├── api/          # Axios-клиент и типизированные методы API
├── components/
│   ├── ui/       # Button, Input, Table, Modal, Loader
│   ├── layout/   # Header / Footer / Layout
│   └── common/   # PageHeader и заготовки страниц
├── pages/        # Home, Categories, Products, Reviews, Orders, Users, Stats, NotFound
├── types/        # Типы backend-моделей и статистики
├── utils/        # Форматтеры денег и дат
├── App.tsx       # Маршрутизация
└── main.tsx      # Точка входа
```

## API

Базовый URL: `/api` (прокси Vite) или `VITE_API_URL` из `.env`.  
Пример: `VITE_API_URL=http://127.0.0.1:8000`.

Клиент: `src/api/client.ts` (интерсептор токена, единый формат ошибок).  
Методы: `categoriesApi`, `productsApi`, `reviewsApi`, `usersApi`, `statsApi`.
