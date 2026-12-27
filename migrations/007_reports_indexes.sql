-- ПЗ 11: индексы для отчётов (фильтры по периоду, KPI).
-- Применяется: python scripts/create_indexes.py
-- CREATE INDEX IF NOT EXISTS — повторный запуск безопасен.

-- KPI и график продаж фильтруют заказы по дате создания.
CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders (createdat);

-- KPI «новые пользователи» считает пользователей за период.
CREATE INDEX IF NOT EXISTS ix_users_createdat ON users (createdat);
