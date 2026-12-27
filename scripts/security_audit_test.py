"""
ПЗ 14: аудит безопасности и производительности.

Проверяет (TestClient, нужен PostgreSQL с migrations/008_auth.sql):
- SQL-инъекции в поиске/фильтрах (ORM параметризует — данные не утекают);
- XSS-payload сохраняется как текст (React экранирует при рендере);
- IDOR: чужие заказы/профили/отзывы недоступны (403);
- пароли не возвращаются в ответах API;
- токен в URL не принимается, просроченный токен -> 401;
- N+1: счётчик SQL-запросов на основных эндпоинтах.
"""

import os
import sys
import uuid
from datetime import timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import event  # noqa: E402

from app.core.security import create_access_token  # noqa: E402
from app.database import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Product, Role, User  # noqa: E402

client = TestClient(app)
SUFFIX = uuid.uuid4().hex[:8]
PASSWORD = "StrongPassword123"

SQLI_PAYLOADS = [
    "' OR '1'='1",
    "' OR '1'='1' --",
    "' UNION SELECT NULL, NULL, NULL --",
    "'; DROP TABLE products; --",
    "' AND SLEEP(5) --",
]


def _make_user(name: str, role: str = "user") -> tuple[dict, str]:
    email = f"{name}-{SUFFIX}@example.com"
    r = client.post("/auth/register", json={"email": email, "name": name.title(), "password": PASSWORD})
    assert r.status_code == 201, r.text
    user = r.json()
    if role != "user":
        db = SessionLocal()
        try:
            role_row = db.query(Role).filter(Role.name == role).first()
            u = db.query(User).filter(User.id == user["id"]).first()
            u.role_id = role_row.id
            db.commit()
        finally:
            db.close()
    token = client.post("/auth/login", json={"email": email, "password": PASSWORD}).json()["access_token"]
    return user, token


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


class QueryCounter:
    def __init__(self):
        self.count = 0
        self._active = False

    def __enter__(self):
        self.count = 0
        self._active = True
        event.listen(engine, "before_cursor_execute", self._listener)
        return self

    def __exit__(self, *exc):
        event.remove(engine, "before_cursor_execute", self._listener)
        self._active = False

    def _listener(self, conn, cursor, statement, parameters, context, executemany):
        if self._active and statement.lstrip().upper().startswith("SELECT"):
            self.count += 1


def main():
    user1, token1 = _make_user("audit1")
    user2, token2 = _make_user("audit2")
    manager, token_manager = _make_user("auditmgr", "manager")
    admin, token_admin = _make_user("auditadm", "admin")

    # 1) SQL-инъекции в поиске
    for payload in SQLI_PAYLOADS:
        for path in ("/products/", "/categories/", "/reviews/"):
            r = client.get(path, params={"search": payload})
            assert r.status_code in (200, 400), (path, payload, r.status_code)
            if r.status_code == 200:
                assert r.json()["total"] == 0, f"SQLi leak in {path}: {payload}"
    r = client.get("/products/", params={"sort_by": "name; DROP TABLE products"})
    assert r.status_code == 400
    print("SQL injection: no leaks, ORM parameterized ok")

    # 2) XSS: payload хранится как текст, рендер экранируется React
    xss = "<script>alert('XSS')</script>"
    r = client.post(
        "/products/",
        json={"category_id": 1, "name": xss, "description": "<img src=x onerror=alert('XSS')>", "price": 1.0, "stock_quantity": 0},
        headers=_auth(token_manager),
    )
    assert r.status_code == 201, r.text
    xss_product = r.json()
    assert xss_product["name"] == xss  # сервер не исполняет и не «чистит» — экранирование на клиенте
    r = client.delete(f"/products/{xss_product['id']}", headers=_auth(token_manager))
    assert r.status_code == 204
    print("XSS: stored as plain text; React escapes (no dangerouslySetInnerHTML) ok")

    # 3) IDOR
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.stock_quantity > 0).first()
        product_id = product.id
    finally:
        db.close()
    order = client.post(
        "/orders/checkout",
        json={"shipping_address": "Audit address", "items": [{"product_id": product_id, "quantity": 1}]},
        headers=_auth(token1),
    ).json()
    assert client.get(f"/orders/{order['id']}", headers=_auth(token2)).status_code == 403
    assert client.post(f"/orders/{order['id']}/cancel", headers=_auth(token2)).status_code == 403
    assert client.get(f"/users/{user1['id']}", headers=_auth(token2)).status_code == 403
    assert client.patch(f"/users/{user1['id']}", json={"name": "Hacked"}, headers=_auth(token2)).status_code == 403
    review = client.post(
        "/reviews/",
        json={"product_id": product_id, "rating": 5, "comment": "audit"},
        headers=_auth(token1),
    ).json()
    assert client.patch(f"/reviews/{review['id']}", json={"rating": 1}, headers=_auth(token2)).status_code == 403
    assert client.delete(f"/reviews/{review['id']}", headers=_auth(token2)).status_code == 403
    print("IDOR: orders/users/reviews protected ok")

    # 4) Пароли не возвращаются
    users_list = client.get("/users/", headers=_auth(token_admin)).json()
    assert all("password_hash" not in u and "password" not in u for u in users_list["items"])
    assert "password_hash" not in client.get("/auth/me", headers=_auth(token1)).json()
    print("passwords never exposed ok")

    # 5) Токен в URL не принимается; просроченный токен -> 401
    assert client.get(f"/auth/me?token={token1}").status_code == 401
    expired = create_access_token({"sub": user1["email"]}, expires_delta=timedelta(minutes=-1))
    assert client.get("/auth/me", headers=_auth(expired)).status_code == 401
    print("token in URL ignored / expired token rejected ok")

    # 6) N+1: счётчик SELECT-запросов
    with QueryCounter() as qc:
        client.get("/orders/", headers=_auth(token_admin))
    orders_queries = qc.count
    assert orders_queries <= 3, f"orders list N+1: {orders_queries} queries"
    with QueryCounter() as qc:
        client.get("/products/", params={"per_page": 10})
    products_queries = qc.count
    assert products_queries <= 3, f"products list N+1: {products_queries} queries"
    with QueryCounter() as qc:
        client.get(f"/reports/documents/invoice/{order['id']}/pdf", headers=_auth(token_manager))
    invoice_queries = qc.count
    assert invoice_queries <= 3, f"invoice N+1: {invoice_queries} queries"
    print(f"N+1 check: orders={orders_queries}, products={products_queries}, invoice={invoice_queries} SELECTs ok")

    print("\nALL SECURITY AUDIT TESTS PASSED")


if __name__ == "__main__":
    main()
