"""Проверка всех CRUD-эндпоинтов на запущенном сервере."""

import json
import os
import urllib.error
import urllib.request

BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

SCENARIOS = {
    "categories": {
        "create": {"name": "Smoke категория", "description": "Тест", "parent_id": None},
        "put": {"name": "Smoke категория PUT", "description": "PUT", "parent_id": None},
        "patch": {"description": "PATCH"},
    },
    "products": {
        "create": {
            "category_id": 1,
            "name": "Smoke товар",
            "description": "Тест",
            "price": 123.45,
            "stock_quantity": 3,
            "image_url": None,
        },
        "put": {
            "category_id": 1,
            "name": "Smoke товар PUT",
            "description": "PUT",
            "price": 234.56,
            "stock_quantity": 4,
            "image_url": None,
        },
        "patch": {"price": 345.67, "stock_quantity": 5},
    },
    "reviews": {
        "create": {"product_id": 1, "user_id": 1, "rating": 5, "comment": "Тест"},
        "put": {"product_id": 1, "user_id": 1, "rating": 4, "comment": "PUT"},
        "patch": {"rating": 3, "comment": "PATCH"},
    },
}


def call(method: str, path: str, body: dict | None = None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(
        BASE + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request) as response:
            raw = response.read()
            return response.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {path} -> {exc.code}: {detail}") from exc


created: dict[str, int] = {}

try:
    for entity, payloads in SCENARIOS.items():
        status, obj = call("POST", f"/{entity}/", payloads["create"])
        assert status == 201, status
        created[entity] = obj["id"]
        print(f"POST  /{entity}/ -> {status}, id={obj['id']}")

        status, page = call("GET", f"/{entity}/?page=1&per_page=100&sort_by=id&sort_order=asc")
        assert status == 200
        assert {"items", "total", "page", "per_page", "total_pages"}.issubset(page)
        assert any(i["id"] == obj["id"] for i in page["items"])
        print(f"GET   /{entity}/ -> {status}, total={page['total']}")

        status, one = call("GET", f"/{entity}/{obj['id']}")
        assert status == 200 and one["id"] == obj["id"]
        print(f"GET   /{entity}/{obj['id']} -> {status}")

        status, _ = call("PUT", f"/{entity}/{obj['id']}", payloads["put"])
        assert status == 200
        print(f"PUT   /{entity}/{obj['id']} -> {status}")

        status, _ = call("PATCH", f"/{entity}/{obj['id']}", payloads["patch"])
        assert status == 200
        print(f"PATCH /{entity}/{obj['id']} -> {status}")
finally:
    for entity in reversed(list(created)):
        status, _ = call("DELETE", f"/{entity}/{created[entity]}")
        assert status == 204, status
        print(f"DELETE /{entity}/{created[entity]} -> {status}")

print("Smoke test: OK")
