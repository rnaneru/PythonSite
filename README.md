# Практическое занятие 13 — аутентификация JWT и RBAC

Проект магазина: **backend** (FastAPI + PostgreSQL + SQLAlchemy) и **frontend** (React + TypeScript + Vite). В этом задании добавлены регистрация/логин на JWT, хэширование паролей bcrypt, ролевая модель доступа (user < manager < admin) и защита маршрутов на backend и frontend.

## Backend

### Аутентификация

- `POST /auth/register` — регистрация (роль по умолчанию `user`), пароль хэшируется **bcrypt** (`passlib`), email уникален (409);
- `POST /auth/login` — выдача JWT (`python-jose`, HS256, срок жизни 30 мин); одинаковое сообщение «Incorrect email or password» при неверном email и пароле (защита от перебора); заблокированный (`is_active=0`) — 403;
- `GET /auth/me` — профиль текущего пользователя из токена;
- `app/core/security.py` — `hash_password`, `verify_password`, `create_access_token`, `decode_token`;
- `app/core/dependencies.py` — `get_current_user` (OAuth2 Bearer) и `require_role` с иерархией ролей;
- секреты только в `.env`: `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES` (в Git не попадают);
- модель `User`: добавлено поле `is_active`; роли `user/manager/admin` — `migrations/008_auth.sql`.

### Защита маршрутов (RBAC)

| Маршруты | Доступ |
|---|---|
| `GET /products`, `/categories`, `/reviews`, каталог | публично |
| `POST/PUT/PATCH/DELETE /categories`, `/products` | manager+ |
| `POST /reviews` | авторизованные (user_id из токена) |
| `PUT/PATCH/DELETE /reviews/{id}` | владелец или admin |
| `/orders/*` | авторизованные; список: user — только свои, manager/admin — все; доступ к заказу: владелец или manager+ |
| `POST /orders/checkout` | **user_id берётся из JWT, не из тела запроса** |
| `/reports/*`, `/stats/*` | manager+ |
| `/users/*` | список/создание/удаление — admin; профиль/изменение — свой или admin (смена роли — только admin) |

Ошибки в едином формате: 401 `UNAUTHORIZED` (с `WWW-Authenticate: Bearer`), 403 `FORBIDDEN`. Защита от IDOR: чужой заказ/профиль недоступны (403).

## Frontend

- `contexts/AuthContext.tsx` — `user/token/login/register/logout/isAdmin/isManager`, восстановление профиля через `/auth/me`;
- `api/client.ts` — интерсепторы: автоматический `Authorization: Bearer`, при 401 — очистка токена и редирект на `/login`;
- страницы `/login` и `/register` (`pages/Auth/`), возврат на исходную страницу после входа;
- `components/ProtectedRoute.tsx` — защита маршрутов с проверкой роли, страница `/forbidden`;
- навигация скрывает пункты по роли; в шапке — имя пользователя, роль и кнопка «Выйти»;
- формы заказа и отзыва больше не содержат `user_id` — он берётся из токена.

## Запуск (Linux)

```bash
cd ~/Учёба/5\ семестр/РКСП/my_project
source .venv/bin/activate
pip install -r requirements.txt
# .env: DATABASE_URL и SECRET_KEY (сгенерировать: python -c "import secrets; print(secrets.token_urlsafe(32))")
python scripts/create_indexes.py   # применит migrations/008_auth.sql (роли, is_active)
uvicorn app.main:app --reload
```

```bash
source ~/.nvm/nvm.sh && nvm use --lts
cd frontend && npm install && npm run dev
```

Swagger: `http://localhost:8000/docs` (кнопка Authorize: логин возвращает токен). Frontend: `http://localhost:5173`.

## Проверка

```bash
.venv/bin/python -m compileall app
.venv/bin/python scripts/auth_test.py            # регистрация, логин, RBAC, IDOR, блокировка
.venv/bin/python scripts/order_business_test.py  # бизнес-операция после рефакторинга checkout
cd frontend && npm run build && npm run lint
```

`auth_test.py` (TestClient) проверяет: bcrypt и отсутствие пароля в ответах, 409 на занятый email, одинаковые сообщения при неверном email/пароле, 401 без токена, 403 user→admin-эндпоинты и user→отчёты, manager→отчёты, IDOR на чужой заказ, `user_id` из токена в checkout и отзывах, блокировку `is_active`.

Postman: группа **Auth & RBAC (ПЗ 13)** — Register → Login (сохраняет `accessToken`) → защищённые запросы и кейсы 401/403.
