"""Проверка статусов ошибок: 400, 404 и конфликтов FOREIGN KEY."""

import json
import os
import urllib.error
import urllib.request

BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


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
            return response.status
    except urllib.error.HTTPError as exc:
        exc.read()
        return exc.code


def check(name: str, method: str, path: str, expected: int, body: dict | None = None):
    actual = call(method, path, body)
    status = "OK" if actual == expected else "FAIL"
    print(f"{status}: {name} — ожидали {expected}, получили {actual}")
    assert actual == expected, name


check("несуществующая категория", "GET", "/categories/999999", 404)
check("товар с несуществующей категорией", "POST", "/products/", 404,
      {"category_id": 999999, "name": "x", "price": 1})
check("отзыв с несуществующим товаром", "POST", "/reviews/", 404,
      {"product_id": 999999, "user_id": 1, "rating": 5})
check("рейтинг вне диапазона", "POST", "/reviews/", 400,
      {"product_id": 1, "user_id": 1, "rating": 6})
check("удаление товара из заказа", "DELETE", "/products/1", 400)
check("удаление категории с товарами", "DELETE", "/categories/2", 400)
check("категория не может быть своим родителем", "PATCH", "/categories/2", 400,
      {"parent_id": 2})
check("невалидное поле сортировки", "GET", "/products/?sort_by=hacker_field", 400)
check("невалидный sort_order", "GET", "/products/?sort_order=sideways", 400)
check("слишком большой per_page", "GET", "/products/?per_page=999", 400)
check("page меньше 1", "GET", "/categories/?page=0", 400)

parent_id = None
child_id = None
try:
    parent_id = json.loads(
        urllib.request.urlopen(
            urllib.request.Request(
                BASE + "/categories/",
                data=json.dumps({"name": "cycle-parent"}).encode(),
                method="POST",
                headers={"Content-Type": "application/json"},
            )
        ).read()
    )["id"]
    child_id = json.loads(
        urllib.request.urlopen(
            urllib.request.Request(
                BASE + "/categories/",
                data=json.dumps({"name": "cycle-child", "parent_id": parent_id}).encode(),
                method="POST",
                headers={"Content-Type": "application/json"},
            )
        ).read()
    )["id"]
    check("цикл в иерархии", "PATCH", f"/categories/{parent_id}", 400,
          {"parent_id": child_id})
finally:
    for entity_id in (child_id, parent_id):
        if entity_id:
            call("DELETE", f"/categories/{entity_id}")

print("Error cases: OK")
