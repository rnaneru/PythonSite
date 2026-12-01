-- ПЗ 6: индексы для фильтрации, поиска, JOIN и агрегации.
-- Применяется: python scripts/create_indexes.py
-- CREATE INDEX IF NOT EXISTS — повторный запуск безопасен.

-- Точные фильтры и сортировка по названию.
CREATE INDEX IF NOT EXISTS ix_categories_name ON categories (name);
CREATE INDEX IF NOT EXISTS ix_products_name ON products (name);
CREATE INDEX IF NOT EXISTS ix_products_price ON products (price);
CREATE INDEX IF NOT EXISTS ix_reviews_rating ON reviews (rating);
CREATE INDEX IF NOT EXISTS ix_reviews_createdat ON reviews (createdat);
CREATE INDEX IF NOT EXISTS ix_reviews_userid ON reviews (userid);

-- Составные индексы под реальные условия WHERE / GROUP BY.
CREATE INDEX IF NOT EXISTS idx_products_category_price ON products (categoryid, price);
CREATE INDEX IF NOT EXISTS idx_products_created_at ON products (createdat);
CREATE INDEX IF NOT EXISTS idx_reviews_product_rating ON reviews (productid, rating);

-- Позиции заказа участвуют в SUM(unit_price * quantity) и JOIN.
CREATE INDEX IF NOT EXISTS ix_order_items_orderid ON order_items (orderid);
CREATE INDEX IF NOT EXISTS ix_order_items_productid ON order_items (productid);

-- ILIKE '%text%' не использует B-tree: триграммы ускоряют поиск по названию.
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX IF NOT EXISTS idx_products_name_trgm ON products USING GIN (name gin_trgm_ops);
