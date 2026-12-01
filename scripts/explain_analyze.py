"""Проверка планов запросов ПЗ 6 через EXPLAIN ANALYZE."""

import sys
from pathlib import Path

from sqlalchemy import text

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import engine  # noqa: E402

QUERIES = {
    "Фильтр: категория + диапазон цен": """
        EXPLAIN ANALYZE
        SELECT productid, name, price FROM products
        WHERE categoryid = 2 AND price BETWEEN 100 AND 100000
        ORDER BY name LIMIT 10
    """,
    "Поиск: ILIKE по name + description": """
        EXPLAIN ANALYZE
        SELECT productid, name FROM products
        WHERE name ILIKE '%phone%' OR description ILIKE '%phone%'
    """,
    "Фильтр по связи + рейтинг": """
        EXPLAIN ANALYZE
        SELECT r.reviewid, r.rating, p.name
        FROM reviews r JOIN products p ON p.productid = r.productid
        WHERE p.categoryid = 2 AND r.rating >= 4
    """,
    "Отчёт: группировка позиций заказа": """
        EXPLAIN ANALYZE
        SELECT productid, SUM(quantity) AS units, SUM(unitprice * quantity) AS revenue
        FROM order_items
        GROUP BY productid
        ORDER BY revenue DESC LIMIT 5
    """,
}


def main() -> None:
    with engine.connect() as connection:
        for title, sql in QUERIES.items():
            print(f"\n=== {title} ===")
            rows = connection.execute(text(sql)).fetchall()
            for (line,) in rows[:20]:
                print(line)


if __name__ == "__main__":
    main()
