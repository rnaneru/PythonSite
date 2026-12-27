# Практическое занятие 14 — аудит безопасности и оптимизация

Проект магазина: **backend** (FastAPI + PostgreSQL + SQLAlchemy) и **frontend** (React + TypeScript + Vite). В этом задании проведён аудит безопасности (SQLi, XSS, CSRF, IDOR), оптимизированы запросы (N+1, индексы, EXPLAIN ANALYZE) и проверены зависимости (pip-audit, npm audit). Полный отчёт: **`docs/audit_report.md`**.

## Задание 1 — аудит безопасности

Автотест `scripts/security_audit_test.py` (TestClient, два пользователя + manager + admin):

- **SQL-инъекции**: payloads (`' OR '1'='1`, `UNION SELECT`, `DROP TABLE`, `SLEEP`) в поиске товаров/категорий/отзывов и в `sort_by` — утечек нет, ORM параметризует запросы;
- **XSS**: `<script>` в названии товара хранится как текст; React экранирует при рендере (`dangerouslySetInnerHTML` в проекте отсутствует);
- **IDOR**: чужие заказы/профили/отзывы → 403;
- пароли не возвращаются в ответах; токен в URL не принимается; просроченный токен → 401;
- **CSRF** не применим: JWT в заголовке `Authorization`, не в cookies.

## Задание 2 — оптимизация запросов

- **N+1 устранены**: PDF-счёт (`selectinload(items).joinedload(product)` + `joinedload(user)`), роль в `get_current_user` (`joinedload(User.role)`);
- счётчик SELECT в тесте: заказы — 3, товары — 2, счёт — 3 запроса;
- **EXPLAIN ANALYZE**: `scripts/explain_analyze.py` + планы в `scripts/reports_test.py`; на тестовом наборе все запросы < 1 мс, Seq Scan оптимален для малых таблиц; индексы готовы к росту данных;
- **индексы**: 29 (FK, фильтры, составные, GIN pg_trgm для поиска, индексы отчётов) — `migrations/006–008`, применение `scripts/create_indexes.py`;
- **пагинация**: везде `page/per_page`, максимум 100.

## Задание 3 — зависимости

- `pip-audit`: 4 advisory в 3 пакетах (ecdsa, python-jose, pillow), исправляющих версий пока нет; применимость к конфигурации проекта оценена в отчёте (HS256-only, секрет не публикуется, нет пользовательских изображений в PDF) — риск принят с компенсациями;
- `npm audit`: **0 уязвимостей**;
- `.env` не отслеживается Git (проверено).

## Запуск (Linux)

```bash
cd ~/Учёба/5\ семестр/РКСП/my_project
source .venv/bin/activate
pip install -r requirements.txt
python scripts/create_indexes.py
uvicorn app.main:app --reload
```

Frontend: `source ~/.nvm/nvm.sh && nvm use --lts && cd frontend && npm install && npm run dev`.

## Проверка

```bash
.venv/bin/python -m compileall app
.venv/bin/python scripts/security_audit_test.py  # SQLi, XSS, IDOR, пароли, токены, N+1
.venv/bin/python scripts/auth_test.py            # регрессия RBAC
.venv/bin/python scripts/reports_test.py         # отчёты + EXPLAIN ANALYZE
.venv/bin/python scripts/explain_analyze.py      # планы запросов ПЗ 6
cd frontend && npm run build && npm run lint && npm audit
```

pip-audit (в отдельном окружении, чтобы не засорять venv проекта):

```bash
python3 -m venv /tmp/audit-venv
/tmp/audit-venv/bin/pip install pip-audit
/tmp/audit-venv/bin/pip-audit -r requirements.txt
```
