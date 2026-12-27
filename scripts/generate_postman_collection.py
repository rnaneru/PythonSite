"""Генератор коллекции Postman: CRUD + фильтры + поиск + статистика (ПЗ 6) + отчёты (ПЗ 11)."""

import json
import uuid
from pathlib import Path

OUTPUT = (
    Path(__file__).resolve().parents[1]
    / "postman"
    / "PythonSite_API.postman_collection.json"
)


def make_url(path: str, query: dict[str, str] | None = None) -> dict:
    parts = path.lstrip("/").split("/")
    result = {"raw": "{{baseUrl}}" + path, "host": ["{{baseUrl}}"], "path": parts}
    if query:
        result["raw"] += "?" + "&".join(f"{k}={v}" for k, v in query.items())
        result["query"] = [{"key": k, "value": str(v)} for k, v in query.items()]
    return result


def status_test(code: int) -> str:
    return (
        f'pm.test("Status {code}", function () {{ pm.response.to.have.status({code}); }});'
    )


def tests_for(kind: str, variable: str = "") -> list[str]:
    if kind == "create":
        return [
            status_test(201),
            "var json = pm.response.json();",
            f'pm.collectionVariables.set("{variable}", json.id);',
            'pm.test("Id returned", function () { pm.expect(json.id).to.be.a("number"); });',
        ]
    if kind == "list":
        return [
            status_test(200),
            "var json = pm.response.json();",
            'pm.test("Has pagination metadata", function () {',
            '  pm.expect(json).to.have.property("items");',
            '  pm.expect(json).to.have.property("total");',
            '  pm.expect(json).to.have.property("page");',
            '  pm.expect(json).to.have.property("per_page");',
            '  pm.expect(json).to.have.property("total_pages");',
            "});",
            'pm.test("Items is array", function () { pm.expect(json.items).to.be.an("array"); });',
        ]
    if kind == "get":
        return [
            status_test(200),
            "var json = pm.response.json();",
            f'pm.test("Id matches", function () {{ pm.expect(json.id).to.eql(Number(pm.collectionVariables.get("{variable}"))); }});',
        ]
    if kind in {"put", "patch"}:
        return [
            status_test(200),
            'pm.test("Id present", function () { pm.expect(pm.response.json().id).to.be.a("number"); });',
        ]
    if kind == "delete":
        return [status_test(204)]
    if kind == "error":
        return [
            'pm.test("Expected error status", function () { pm.expect(pm.response.code).to.be.oneOf([400, 404, 409]); });',
            'pm.test("Has error_code", function () { pm.expect(pm.response.json()).to.have.property("error_code"); });',
        ]
    if kind == "stats":
        return [
            status_test(200),
            'pm.test("Stats is array", function () { pm.expect(pm.response.json()).to.be.an("array"); });',
        ]
    if kind == "stats_object":
        return [
            status_test(200),
            'pm.test("Stats is object", function () { pm.expect(pm.response.json()).to.be.an("object"); });',
        ]
    if kind == "download":
        return [
            status_test(200),
            'pm.test("Attachment header", function () { pm.expect(pm.response.headers.get("Content-Disposition")).to.include("attachment"); });',
        ]
    if kind == "register":
        return [
            status_test(201),
            'var json = pm.response.json();',
            'pm.collectionVariables.set("authEmail", json.email);',
            'pm.test("No password in response", function () { pm.expect(json).to.not.have.property("password_hash"); });',
        ]
    if kind == "login":
        return [
            status_test(200),
            'var json = pm.response.json();',
            'pm.collectionVariables.set("accessToken", json.access_token);',
            'pm.test("Token returned", function () { pm.expect(json.access_token).to.be.a("string"); });',
        ]
    raise ValueError(kind)


def make_request(
    name: str,
    method: str,
    path: str,
    *,
    kind: str,
    variable: str = "",
    body: dict | None = None,
    query: dict[str, str] | None = None,
    extra_tests: list[str] | None = None,
    bearer: bool = False,
) -> dict:
    headers = [{"key": "Content-Type", "value": "application/json"}] if body else []
    if bearer:
        headers.append({"key": "Authorization", "value": "Bearer {{accessToken}}"})
    request = {
        "method": method,
        "header": headers,
        "url": make_url(path, query),
    }
    if body is not None:
        request["body"] = {
            "mode": "raw",
            "raw": json.dumps(body, ensure_ascii=False, indent=2),
            "options": {"raw": {"language": "json"}},
        }
    return {
        "name": name,
        "event": [
            {
                "listen": "test",
                "script": {
                    "type": "text/javascript",
                    "exec": tests_for(kind, variable) + (extra_tests or []),
                },
            }
        ],
        "request": request,
        "response": [],
    }


category_create = {"name": "Тестовая категория", "description": "Создано через Postman", "parent_id": None}
category_put = {"name": "Тестовая категория PUT", "description": "Полностью обновлено", "parent_id": None}
category_patch = {"description": "Частично обновлено"}

product_create = {
    "category_id": 1,
    "name": "Тестовый товар",
    "description": "Создано через Postman",
    "price": 199.99,
    "stock_quantity": 5,
    "image_url": "/img/test.jpg",
}
product_put = {
    "category_id": 1,
    "name": "Тестовый товар PUT",
    "description": "Полностью обновлено",
    "price": 249.99,
    "stock_quantity": 10,
    "image_url": "/img/test-put.jpg",
}
product_patch = {"price": 299.99, "stock_quantity": 15}

review_create = {"product_id": 1, "user_id": 1, "rating": 5, "comment": "Отличный товар"}
review_put = {"product_id": 1, "user_id": 1, "rating": 4, "comment": "Полностью обновлённый отзыв"}
review_patch = {"rating": 3, "comment": "Частично обновлённый отзыв"}


def crud_group(entity: str, variable: str, create_body: dict, put_body: dict, patch_body: dict) -> dict:
    prefix = f"/{entity}/"
    item = f"{prefix}{{{variable}}}"
    return {
        "name": entity.capitalize(),
        "item": [
            make_request("Create", "POST", prefix, kind="create", variable=variable, body=create_body),
            make_request(
                "List (page/per_page/sort)",
                "GET",
                prefix,
                kind="list",
                query={"page": "1", "per_page": "10", "sort_by": "id", "sort_order": "asc"},
            ),
            make_request("Get by id", "GET", item, kind="get", variable=variable),
            make_request("Replace (PUT)", "PUT", item, kind="put", body=put_body),
            make_request("Update (PATCH)", "PATCH", item, kind="patch", body=patch_body),
            make_request("Delete", "DELETE", item, kind="delete"),
        ],
    }


filter_search_group = {
    "name": "Filtering & search",
    "item": [
        make_request(
            "Products: цена + наличие + сортировка",
            "GET", "/products/", kind="list",
            query={"min_price": "1000", "max_price": "20000", "in_stock": "true",
                   "sort_by": "price", "sort_order": "desc", "per_page": "10"},
            extra_tests=['pm.test("Price range", function () { pm.response.json().items.forEach(function (i) { pm.expect(Number(i.price)).to.be.within(1000, 20000); }); });'],
        ),
        make_request(
            "Products: поиск ILIKE (name + description)",
            "GET", "/products/", kind="list",
            query={"search": "iPhone"},
            extra_tests=['pm.test("Search matches", function () { pm.expect(pm.response.json().total).to.be.above(0); });'],
        ),
        make_request(
            "Products: фильтр по связи (category_name)",
            "GET", "/products/", kind="list",
            query={"category_name": "Электроника", "per_page": "10"},
        ),
        make_request(
            "Products: все параметры вместе",
            "GET", "/products/", kind="list",
            query={"category_id": "2", "min_price": "1000", "search": "iPhone",
                   "sort_by": "price", "sort_order": "desc", "page": "1", "per_page": "5"},
        ),
        make_request(
            "Categories: root_only + has_products",
            "GET", "/categories/", kind="list",
            query={"root_only": "true", "has_products": "true", "sort_by": "name"},
        ),
        make_request(
            "Reviews: рейтинг + поиск",
            "GET", "/reviews/", kind="list",
            query={"min_rating": "4", "max_rating": "5", "search": "iPhone"},
        ),
        make_request(
            "Ошибка: min_price > max_price",
            "GET", "/products/", kind="error",
            query={"min_price": "500", "max_price": "100"},
        ),
    ],
}

analytics_group = {
    "name": "Stats & reports",
    "item": [
        make_request(
            "Overview (count/sum/avg/min/max)",
            "GET", "/stats/overview", kind="stats_object",
            extra_tests=[
                'pm.test("Has overview fields", function () {',
                '  var json = pm.response.json();',
                '  pm.expect(json).to.have.property("total_products");',
                '  pm.expect(json).to.have.property("total_revenue");',
                '  pm.expect(json).to.have.property("avg_rating");',
                "});",
            ],
        ),
        make_request(
            "Products by category (GROUP BY + HAVING)",
            "GET", "/stats/products-by-category", kind="stats",
            query={"min_products": "1"},
            extra_tests=['pm.test("Group has product_count", function () { pm.response.json().forEach(function (i) { pm.expect(i).to.have.property("product_count"); }); });'],
        ),
        make_request(
            "Orders by status (GROUP BY)",
            "GET", "/stats/orders-by-status", kind="stats",
            extra_tests=['pm.test("Group has revenue", function () { pm.response.json().forEach(function (i) { pm.expect(i).to.have.property("total_revenue"); }); });'],
        ),
        make_request(
            "Top products (RANK OVER)",
            "GET", "/stats/top-products", kind="stats",
            query={"limit": "5"},
            extra_tests=['pm.test("Top has rank", function () { pm.response.json().forEach(function (i) { pm.expect(i).to.have.property("rank"); }); });'],
        ),
        make_request(
            "Sales by month",
            "GET", "/stats/sales-by-month", kind="stats",
        ),
    ],
}

reports_period = {"date_from": "2000-01-01", "date_to": "2100-01-01"}

reports_group = {
    "name": "Reports (ПЗ 11)",
    "item": [
        make_request(
            "Dashboard KPI (month)",
            "GET", "/reports/dashboard/kpi", kind="stats_object",
            query={"period": "month"},
            extra_tests=[
                'pm.test("Has KPI fields", function () {',
                '  var json = pm.response.json();',
                '  pm.expect(json).to.have.property("total_revenue");',
                '  pm.expect(json).to.have.property("total_orders");',
                '  pm.expect(json).to.have.property("avg_order");',
                '  pm.expect(json).to.have.property("new_users");',
                "});",
            ],
        ),
        make_request(
            "Sales chart (week)",
            "GET", "/reports/dashboard/sales-chart", kind="stats",
            query={"period": "week"},
            extra_tests=['pm.test("Point has date/total", function () { pm.response.json().forEach(function (p) { pm.expect(p).to.have.property("date"); pm.expect(p).to.have.property("total"); }); });'],
        ),
        make_request(
            "Top products (limit 10)",
            "GET", "/reports/dashboard/top-products", kind="stats",
            query={"limit": "10"},
        ),
        make_request(
            "Sales by category (JSON)",
            "GET", "/reports/analytics/sales-by-category", kind="stats",
            query=reports_period,
            extra_tests=['pm.test("Row has category/total_amount", function () { pm.response.json().forEach(function (r) { pm.expect(r).to.have.property("category"); pm.expect(r).to.have.property("total_amount"); }); });'],
        ),
        make_request(
            "Export CSV",
            "GET", "/reports/analytics/sales-by-category/csv", kind="download",
            query=reports_period,
        ),
        make_request(
            "Export Excel",
            "GET", "/reports/analytics/sales-by-category/excel", kind="download",
            query=reports_period,
        ),
        make_request(
            "Universal export (format=excel)",
            "GET", "/reports/analytics/sales-by-category/export", kind="download",
            query={**reports_period, "format": "excel"},
        ),
        make_request(
            "Invoice PDF",
            "GET", "/reports/documents/invoice/1/pdf", kind="download",
        ),
        make_request("Invoice: missing order", "GET", "/reports/documents/invoice/999999/pdf", kind="error"),
        make_request("KPI: invalid period", "GET", "/reports/dashboard/kpi", kind="error", query={"period": "decade"}),
    ],
}

auth_group = {
    "name": "Auth & RBAC (ПЗ 13)",
    "item": [
        make_request(
            "Register",
            "POST", "/auth/register", kind="register",
            body={"email": "postman_{{$timestamp}}@example.com", "name": "Postman User", "password": "StrongPassword123"},
        ),
        make_request(
            "Login (save token)",
            "POST", "/auth/login", kind="login",
            body={"email": "{{authEmail}}", "password": "StrongPassword123"},
        ),
        make_request("Me", "GET", "/auth/me", kind="stats_object", bearer=True),
        make_request("My orders", "GET", "/orders/", kind="list", bearer=True),
        make_request("KPI as regular user -> 403", "GET", "/reports/dashboard/kpi", kind="error", bearer=True, query={"period": "month"}),
        make_request("Orders without token -> 401", "GET", "/orders/", kind="error"),
        make_request("Users as regular user -> 403", "GET", "/users/", kind="error", bearer=True),
        make_request(
            "Login wrong password -> 401",
            "POST", "/auth/login", kind="error",
            body={"email": "{{authEmail}}", "password": "WrongPassword1"},
        ),
    ],
}

errors_group = {
    "name": "Validation & errors",
    "item": [
        make_request(
            "Invalid sort_by",
            "GET", "/products/", kind="error",
            query={"sort_by": "hacker_field"},
        ),
        make_request(
            "Invalid sort_order",
            "GET", "/products/", kind="error",
            query={"sort_order": "sideways"},
        ),
        make_request(
            "Per page too large",
            "GET", "/products/", kind="error",
            query={"per_page": "999"},
        ),
        make_request("Not found category", "GET", "/categories/999999", kind="error"),
        make_request(
            "Invalid rating",
            "POST", "/reviews/", kind="error",
            body={"product_id": 1, "user_id": 1, "rating": 6},
        ),
    ],
}

collection = {
    "info": {
        "_postman_id": str(uuid.uuid4()),
        "name": "PythonSite API — ПЗ 13 (JWT, RBAC + отчёты)",
        "description": (
            "CRUD для categories, products, reviews + пагинация/сортировка (ПЗ 5) "
            "+ серверные фильтры, ILIKE-поиск, JOIN, GROUP BY и статистика (ПЗ 6) "
            "+ модуль отчётов: KPI-дашборд, продажи по категориям, экспорт CSV/Excel, PDF-счёт (ПЗ 11) "
            "+ аутентификация JWT и RBAC user/manager/admin (ПЗ 13). "
            "Переменная baseUrl = http://localhost:8000. Группа Auth: Register → Login сохраняет accessToken."
        ),
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "item": [
        crud_group("categories", "categoryId", category_create, category_put, category_patch),
        crud_group("products", "productId", product_create, product_put, product_patch),
        crud_group("reviews", "reviewId", review_create, review_put, review_patch),
        filter_search_group,
        analytics_group,
        reports_group,
        auth_group,
        errors_group,
    ],
    "variable": [
        {"key": "baseUrl", "value": "http://localhost:8000"},
        {"key": "authEmail", "value": ""},
        {"key": "accessToken", "value": ""},
        {"key": "categoryId", "value": "1"},
        {"key": "productId", "value": "1"},
        {"key": "reviewId", "value": "1"},
    ],
}

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(json.dumps(collection, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Создан файл: {OUTPUT}")
