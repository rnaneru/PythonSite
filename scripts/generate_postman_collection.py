"""Генератор коллекции Postman для ПЗ 5 (CRUD + пагинация + сортировка + ошибки)."""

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
) -> dict:
    request = {
        "method": method,
        "header": [{"key": "Content-Type", "value": "application/json"}] if body else [],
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
                "script": {"type": "text/javascript", "exec": tests_for(kind, variable)},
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


errors_group = {
    "name": "Validation & errors",
    "item": [
        make_request(
            "Invalid sort_by",
            "GET",
            "/products/",
            kind="error",
            query={"sort_by": "hacker_field"},
        ),
        make_request(
            "Invalid sort_order",
            "GET",
            "/products/",
            kind="error",
            query={"sort_order": "sideways"},
        ),
        make_request(
            "Per page too large",
            "GET",
            "/products/",
            kind="error",
            query={"per_page": "999"},
        ),
        make_request("Not found category", "GET", "/categories/999999", kind="error"),
        make_request(
            "Invalid rating",
            "POST",
            "/reviews/",
            kind="error",
            body={"product_id": 1, "user_id": 1, "rating": 6},
        ),
    ],
}

collection = {
    "info": {
        "_postman_id": str(uuid.uuid4()),
        "name": "PythonSite API — ПЗ 5 (пагинация, сортировка, ошибки)",
        "description": (
            "CRUD для categories, products, reviews. "
            "GET-списки возвращают пагинацию и метаданные. "
            "Переменная baseUrl = http://localhost:8000."
        ),
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "item": [
        crud_group("categories", "categoryId", category_create, category_put, category_patch),
        crud_group("products", "productId", product_create, product_put, product_patch),
        crud_group("reviews", "reviewId", review_create, review_put, review_patch),
        errors_group,
    ],
    "variable": [
        {"key": "baseUrl", "value": "http://localhost:8000"},
        {"key": "categoryId", "value": "1"},
        {"key": "productId", "value": "1"},
        {"key": "reviewId", "value": "1"},
    ],
}

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(json.dumps(collection, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Создан файл: {OUTPUT}")
