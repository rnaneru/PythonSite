-- ПЗ 13: аутентификация и RBAC.
-- Применяется: python scripts/create_indexes.py (вместе с индексами).

-- Канонические роли для иерархии user < manager < admin.
INSERT INTO roles (rolename) VALUES ('user'), ('manager'), ('admin')
ON CONFLICT (rolename) DO NOTHING;

-- Флаг активности пользователя (блокировка входа).
ALTER TABLE users ADD COLUMN IF NOT EXISTS isactive INTEGER NOT NULL DEFAULT 1;
