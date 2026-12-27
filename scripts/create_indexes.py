"""Применить SQL-миграции с индексами (ПЗ 6, ПЗ 11) к текущей БД."""

import sys
from pathlib import Path

from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Импорт app.main создаёт таблицы (Base.metadata.create_all) — до индексов,
# иначе на пустой БД CREATE INDEX падает.
import app.main  # noqa: F401,E402
from app.database import engine  # noqa: E402

MIGRATIONS = [
    ROOT / "migrations" / "006_filtering_indexes.sql",
    ROOT / "migrations" / "007_reports_indexes.sql",
    ROOT / "migrations" / "008_auth.sql",
]


def statements(sql: str) -> list[str]:
    lines = [line for line in sql.splitlines() if not line.lstrip().startswith("--")]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def main() -> None:
    with engine.begin() as connection:
        for migration in MIGRATIONS:
            sql = migration.read_text(encoding="utf-8")
            for statement in statements(sql):
                connection.execute(text(statement))
                print(f"OK: {' '.join(statement.split())[:90]}")

    with engine.connect() as connection:
        rows = connection.execute(
            text(
                "SELECT indexname FROM pg_indexes "
                "WHERE schemaname = 'public' ORDER BY indexname"
            )
        ).fetchall()
        print(f"\nИндексов в БД: {len(rows)}")
        for (name,) in rows:
            print(f"  - {name}")


if __name__ == "__main__":
    main()
