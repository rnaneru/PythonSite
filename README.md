# Практическое занятие 15 — контейнеризация и развёртывание (Docker)

Проект магазина: **backend** (FastAPI + PostgreSQL + SQLAlchemy), **frontend** (React + TypeScript + Vite), **СУБД** (PostgreSQL). Весь стек разворачивается одной командой `docker compose up`.

## Архитектура стека

```
┌──────────────────┐      ┌──────────────────┐      ┌──────────────────┐
│ frontend (nginx) │──────│  app (FastAPI)   │──────│ db (PostgreSQL)  │
│ :80 → localhost  │ /api │ uvicorn :8000    │      │ :5432 (внутр.)   │
└──────────────────┘      └──────────────────┘      └──────────────────┘
```

- frontend общается с backend по имени сервиса `http://app:8000` (nginx проксирует `/api/*`, снимая префикс — роутеры FastAPI без `/api`, как и в dev-прокси Vite);
- backend подключается к БД по имени сервиса `db:5432` (`DATABASE_URL` собирается в compose);
- данные БД живут в volume `postgres_data` и переживают `docker compose down`;
- backend стартует только после healthcheck БД (`depends_on: condition: service_healthy`);
- при старте backend применяет идемпотентные миграции (`scripts/create_indexes.py`: индексы + роли RBAC).

## Файлы контейнеризации

| Файл | Назначение |
|---|---|
| `Dockerfile` | backend: `python:3.13-slim` + системные библиотеки WeasyPrint и шрифты DejaVu (кириллица в PDF); зависимости отдельным кэшируемым слоем; `uvicorn --host 0.0.0.0` |
| `.dockerignore` | в контекст не попадают venv, .env, frontend, git |
| `frontend/Dockerfile` | multi-stage: `node:22-alpine` (npm ci + build) → `nginx:alpine` (только `dist`, ~25 МБ, без node_modules и исходников) |
| `frontend/nginx.conf` | SPA (`try_files ... /index.html`), прокси `/api/` → `app:8000/`, `/docs` и `/openapi.json`, кэш статики |
| `docker-compose.yml` | три сервиса, сеть `app_network`, volume `postgres_data`, healthcheck БД |
| `.env.example` | шаблон конфигурации (коммитится); реальный `.env` — нет |

Порт контейнерной БД наружу **не пробрасывается**: на машине разработчика локальный PostgreSQL занимает 5432. Отладка: `docker exec -it shop_db psql -U postgres -d shopDB`.

## Запуск с нуля (Linux)

```bash
cd ~/Учёба/5\ семестр/РКСП/my_project
cp .env.example .env
# задать в .env: SECRET_KEY (python -c "import secrets; print(secrets.token_urlsafe(32))") и DB_PASSWORD
docker compose up --build -d
```

Проверка:

```bash
docker compose ps                      # db: Up (healthy), app/frontend: Up
curl http://localhost/api/products/    # API через nginx
curl http://localhost/api/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"demo@example.com","name":"Demo User","password":"StrongPassword123"}'
```

- Frontend: `http://localhost/` (SPA-роутинг работает при обновлении страницы);
- API через nginx: `http://localhost/api/...` (например `/api/products/`, `/api/orders/`);
- Swagger: `http://localhost/docs`;
- данные сохраняются после перезапуска: `docker compose restart` (или `down` + `up` без `-v`).

Остановка: `docker compose down` (данные остаются в volume); `docker compose down -v` — **удалит данные БД**.

## Локальная разработка (без Docker)

Backend: `source .venv/bin/activate && uvicorn app.main:app --reload` (нужен локальный PostgreSQL и `.env` с `DATABASE_URL`, `SECRET_KEY`).
Frontend: `source ~/.nvm/nvm.sh && nvm use --lts && cd frontend && npm install && npm run dev` → `http://localhost:5173` (прокси `/api` на `:8000`).

## Проверка

```bash
docker compose up --build -d
docker compose ps
curl -s http://localhost/api/products/ | head -c 200
curl -s -o /dev/null -w '%{http_code}' http://localhost/docs        # 200
curl -s -o /dev/null -w '%{http_code}' http://localhost/orders      # 200 (SPA index.html)
docker compose logs app | tail -20                                   # миграции + старт uvicorn
```

CORS настроен явным списком origin (`CORS_ORIGINS`, не `*`). Секреты — только в `.env` (в Git не попадает), шаблон — `.env.example`.
