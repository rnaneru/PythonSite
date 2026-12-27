# Отчёт по аудиту безопасности и оптимизации (ПЗ 14)

Дата: 2026-12-27. Проверяемый стек: FastAPI + SQLAlchemy + PostgreSQL, React + TypeScript.
Автотесты: `scripts/security_audit_test.py`, `scripts/auth_test.py` (TestClient, реальная БД).

## 1. Чек-лист безопасности

### Аутентификация
- [x] Пароли хэшированы bcrypt (passlib), в БД только `password_hash`;
- [x] JWT с ограниченным временем жизни (30 мин, `ACCESS_TOKEN_EXPIRE_MINUTES`);
- [x] `SECRET_KEY` в `.env`, не в коде; `.env` не отслеживается Git (проверено `git ls-files`);
- [x] Одинаковое сообщение «Incorrect email or password» при неверном email и пароле (тест).

### Авторизация
- [x] Защищённые эндпоинты требуют токен (401 без токена — тест);
- [x] RBAC user/manager/admin с иерархией (403 user→admin/reports — тест);
- [x] Пользователь видит только свои заказы (список фильтруется на уровне запроса);
- [x] `user_id` берётся из токена в checkout и отзывах (поле в теле игнорируется — тест).

### Валидация
- [x] Все входные данные через Pydantic (типы, длины, диапазоны);
- [x] `per_page ≤ 100` во всех списках, `quantity ≤ 1000`, сортировка по whitelist полей.

### Передача данных
- [x] Пароли/хэши не возвращаются в ответах (проверено на `/users/`, `/auth/me`);
- [x] Токен только в заголовке `Authorization`; токен в URL не принимается (тест);
- [x] CORS: middleware не включён — cross-origin запросы браузером запрещены; в dev и Docker frontend и API одного origin (прокси). При добавлении CORS — только явный список origin, не `*`.

### Уязвимости
- [x] **SQL-инъекции**: payloads `' OR '1'='1`, `' UNION SELECT ...`, `'; DROP TABLE ...`, `' AND SLEEP(5)` в `search` товаров/категорий/отзывов и в `sort_by` — утечек нет (0 записей либо 400), ORM параметризует запросы;
- [x] **XSS**: `<script>alert('XSS')</script>` в названии товара сохраняется как текст; React экранирует значения при рендере, `dangerouslySetInnerHTML`/`innerHTML` в коде отсутствуют (проверено поиском); Jinja2 в PDF-шаблонах с автоэкранированием;
- [x] **CSRF**: JWT передаётся в заголовке (не в cookies) — вредоносный сайт не может добавить кастомный заголовок, CSRF не применим;
- [x] **IDOR**: чужой заказ (GET/cancel), чужой профиль (GET/PATCH), чужой отзыв (PATCH/DELETE) → 403 (тест двумя пользователями).

## 2. Найденные проблемы и исправления

| Проблема | Исправление |
|---|---|
| N+1 в PDF-счёте: позиции и товар каждой позиции грузились отдельными запросами | `selectinload(Order.items).joinedload(OrderItem.product)` + `joinedload(Order.user)` в `document_service.py` |
| +1 SELECT на каждый защищённый запрос: ленивая загрузка роли в `get_current_user` | `joinedload(User.role)` в `app/core/dependencies.py` |
| (ранее, ПЗ10) `FOR UPDATE` поверх `LEFT JOIN` — отмена заказа падала на PostgreSQL | `selectinload` вместо `joinedload` в `get_by_id_for_update` |
| (ранее, ПЗ10) повторная отмена не давала `INVALID_ORDER_STATE` | убран ранний возврат при совпадении статусов |

Счётчик SELECT-запросов после оптимизации (тест): список заказов — **3**, список товаров — **2**, PDF-счёт — **3**.

## 3. EXPLAIN ANALYZE

Запросы: `scripts/explain_analyze.py` (фильтры/поиск ПЗ 6) и `scripts/reports_test.py` (KPI и продажи по категориям).

Результаты на тестовом наборе (5 товаров, ~50 заказов, ~80 позиций):
- все запросы выполняются за **< 1 мс** (Execution Time 0.02–0.16 мс);
- планировщик выбирает **Seq Scan** — для таблиц в несколько страниц памяти это дешевле Index Scan; это ожидаемо и оптимально на малых данных;
- индексы созданы под WHERE/JOIN/GROUP BY/ORDER BY и вступят в работу при росте данных (планировщик переключится на Index Scan, когда селективность оправдает стоимость);
- поиск `ILIKE '%text%'` B-tree не использует — для него создан GIN-триграммный индекс `idx_products_name_trgm` (pg_trgm).

Пример (KPI-фильтр заказов за 30 дней, до/после создания `idx_orders_created_at`): план идентичен (Seq Scan, ~0.03 мс) — на 50 строках индекс не выгоден; на больших таблицах даёт Index Scan по диапазону дат.

## 4. Индексы (29, включая PK/unique)

Пользовательские индексы:
- FK: `ix_orders_userid`, `ix_order_items_orderid`, `ix_order_items_productid`, `ix_products_categoryid`, `ix_reviews_productid`, `ix_reviews_userid`;
- фильтры/сортировки: `ix_categories_name`, `ix_products_name`, `ix_products_price`, `ix_reviews_rating`, `ix_reviews_createdat`, `ix_orders_status`, `ix_users_email`;
- составные: `idx_products_category_price`, `idx_reviews_product_rating`, `idx_orders_status_date`;
- отчёты (ПЗ 11): `idx_orders_created_at`, `ix_users_createdat`;
- полнотекстовый поиск: `idx_products_name_trgm` (GIN, pg_trgm), `idx_products_created_at`.

Применение: `python scripts/create_indexes.py` (миграции 006–008, `IF NOT EXISTS` — идемпотентно).

## 5. Аудит зависимостей

### pip-audit (backend)
Найдено **4 известных уязвимости в 3 пакетах**; исправляющих версий на дату аудита **не выпущено** (пакеты уже последних версий):

| Пакет | Версия | Advisory | Применимость к проекту |
|---|---|---|---|
| ecdsa | 0.19.2 | PYSEC-2026-1325 (Minerva timing attack на P-256) | **Не эксплуатируется**: используется только HS256, EC-подписи не выполняются |
| python-jose | 3.5.0 | PYSEC-2026-4298 (HMAC key confusion с DER-ключами) | **Не эксплуатируется**: симметричный секрет из `.env`, асимметричные ключи не используются; decode строго `algorithms=[HS256]` |
| pillow | 13.0.0 | CVE-2026-137940 (ImageMath overflow, режим I) | **Минимальная поверхность**: WeasyPrint рендерит наши шаблоны без пользовательских изображений |

Решение: риск принят с компенсациями (строгий allowlist алгоритмов, секрет не публикуется, нет пользовательских картинок в PDF); отслеживать выход исправленных версий и обновить `requirements.txt`.

### npm audit (frontend)
**0 уязвимостей**.

## 6. Пагинация
Все списки имеют `page/per_page`, максимум `per_page = 100` (товары, категории, отзывы, заказы, пользователи).
