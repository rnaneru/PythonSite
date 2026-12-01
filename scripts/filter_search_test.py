"""Проверка фильтрации, ILIKE-поиска, статистики и отчётов (ПЗ 6)."""

import json
import os
import urllib.error
import urllib.parse
import urllib.request

BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


def call(path: str):
    request = urllib.request.Request(BASE + path, method="GET")
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def ok(name: str, condition: bool, detail: str = "") -> None:
    status = "OK" if condition else "FAIL"
    print(f"{status}: {name}{(' — ' + detail) if detail else ''}")
    assert condition, name


# --- Точные фильтры, диапазоны, связь, поиск -------------------------------
status, page = call("/products/?min_price=1000&max_price=20000")
ok("products: фильтр по цене", status == 200 and page["total"] > 0,
   f"total={page['total']}")
ok("products: цены в диапазоне",
   all(1000 <= float(item["price"]) <= 20000 for item in page["items"]))

status, page = call("/products/?search=iPhone")
ok("products: ILIKE-поиск", status == 200 and page["total"] >= 1,
   f"total={page['total']}")
ok("products: поиск по name/description",
   all("iphone" in (item["name"] + " " + (item.get("description") or "")).lower()
       for item in page["items"]))

status, page = call(
    "/products/?category_id=2&in_stock=true&sort_by=price&sort_order=desc"
    "&page=1&per_page=5"
)
prices = [float(item["price"]) for item in page["items"]]
ok("products: фильтр + сортировка + пагинация",
   status == 200 and len(prices) <= 5 and prices == sorted(prices, reverse=True)
   and all(item["category_id"] == 2 and item["stock_quantity"] > 0
           for item in page["items"]))

# Ожидаемое число записей считаем из полной выборки только внутри теста.
_, all_in_category = call("/products/?category_id=2&per_page=100")
expected = [
    item for item in all_in_category["items"]
    if float(item["price"]) >= 1000
    and "iphone" in (item["name"] + " " + (item.get("description") or "")).lower()
]
status, combined = call(
    "/products/?category_id=2&min_price=1000&search=iPhone&sort_by=price"
    "&sort_order=desc&per_page=100"
)
ok("products:_ALL фильтры вместе", status == 200 and combined["total"] == len(expected),
   f"expected={len(expected)}, actual={combined['total']}")

status, error = call("/products/?min_price=500&max_price=100")
ok("products: невалидный диапазон цен", status == 400
   and error.get("error_code") == "BAD_REQUEST")

status, page = call("/categories/?root_only=true")
ok("categories: только корневые", status == 200 and page["total"] > 0
   and all(item["parent_id"] is None for item in page["items"]))

status, page = call("/categories/?has_products=true&sort_by=name")
ok("categories: JOIN с товарами", status == 200 and page["total"] > 0,
   f"total={page['total']}")

term = urllib.parse.quote("Электроника")
status, page = call(f"/categories/?search={term}")
ok("categories: ILIKE-поиск", status == 200 and page["total"] >= 1,
   f"total={page['total']}")

status, page = call("/reviews/?min_rating=5&max_rating=5")
ok("reviews: фильтр по рейтингу", status == 200 and page["total"] > 0
   and all(item["rating"] == 5 for item in page["items"]))

status, page = call("/reviews/?search=iPhone")
ok("reviews: поиск по comment + товару", status == 200 and page["total"] >= 1,
   f"total={page['total']}")

# --- Статистика и отчёты --------------------------------------------------
status, overview = call("/stats/overview")
required = {
    "total_categories", "total_products", "total_users", "total_orders",
    "total_reviews", "total_stock", "low_stock_products", "min_price",
    "max_price", "avg_price", "avg_rating", "total_revenue", "avg_order_value",
}
ok("stats: overview", status == 200 and required.issubset(overview)
   and overview["total_products"] > 0 and float(overview["total_revenue"]) > 0)

status, rows = call("/stats/products-by-category?min_products=1")
ok("stats: GROUP BY категория + HAVING", status == 200 and len(rows) > 0
   and all(item["product_count"] >= 1 for item in rows), f"groups={len(rows)}")

status, rows = call("/stats/orders-by-status")
ok("stats: GROUP BY статус", status == 200 and len(rows) > 0
   and all(item["order_count"] >= 1 for item in rows), f"groups={len(rows)}")

status, rows = call("/stats/top-products?limit=5")
revenues = [float(item["revenue"]) for item in rows]
ok("report: топ товаров", status == 200 and 0 < len(rows) <= 5
   and revenues == sorted(revenues, reverse=True)
   and all(item["rank"] >= 1 for item in rows))

status, rows = call("/stats/sales-by-month")
ok("report: продажи по месяцам", status == 200 and len(rows) > 0
   and all(len(item["month"]) == 7 for item in rows))

status, error = call("/stats/top-products?limit=999")
ok("stats: валидация limit", status == 400
   and error.get("error_code") == "VALIDATION_ERROR")

print("Filter/search/stats test: OK")
