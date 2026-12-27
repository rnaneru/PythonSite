"""
ПЗ 13: проверка аутентификации, RBAC и защиты от IDOR.

Проверяет (через TestClient, нужен PostgreSQL с применённой migrations/008_auth.sql):
- регистрацию, занятый email, bcrypt-хэш (пароль не возвращается);
- логин: одинаковое сообщение при неверном email/пароле, блокировку is_active;
- /auth/me и 401 без/с невалидным токеном;
- RBAC: user -> 403 на /users/ и /reports, manager -> отчёты, admin -> пользователи;
- IDOR: чужой заказ недоступен (403), список заказов обычного user — только свои;
- user_id из токена: checkout игнорирует user_id в теле;
- отзыв создаётся от имени текущего пользователя.
"""

import os
import sys
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from fastapi.testclient import TestClient  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Product, Role, User  # noqa: E402

client = TestClient(app)
SUFFIX = uuid.uuid4().hex[:8]
PASSWORD = "StrongPassword123"


def _register(name: str) -> dict:
    email = f"{name}-{SUFFIX}@example.com"
    response = client.post("/auth/register", json={"email": email, "name": name.title(), "password": PASSWORD})
    assert response.status_code == 201, response.text
    body = response.json()
    assert "password_hash" not in body and "password" not in body
    return {"email": email, "id": body["id"]}


def _login(email: str, password: str = PASSWORD) -> str:
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _set_role(email: str, role_name: str) -> None:
    db = SessionLocal()
    try:
        role = db.query(Role).filter(Role.name == role_name).first()
        assert role is not None, f"role {role_name} missing (run scripts/create_indexes.py)"
        user = db.query(User).filter(User.email == email).first()
        user.role_id = role.id
        db.commit()
    finally:
        db.close()


def main():
    user1 = _register("user1")
    user2 = _register("user2")
    manager = _register("manager")
    admin = _register("admin")
    _set_role(manager["email"], "manager")
    _set_role(admin["email"], "admin")
    print("register ok (password not exposed)")

    # Занятый email
    response = client.post("/auth/register", json={"email": user1["email"], "name": "Dup", "password": PASSWORD})
    assert response.status_code == 409 and response.json()["error_code"] == "CONFLICT"
    print("duplicate email -> 409 ok")

    # Логин: одинаковое сообщение для неверного email и пароля
    r_wrong_pass = client.post("/auth/login", json={"email": user1["email"], "password": "WrongPassword1"})
    r_wrong_email = client.post("/auth/login", json={"email": f"nobody-{SUFFIX}@example.com", "password": PASSWORD})
    assert r_wrong_pass.status_code == r_wrong_email.status_code == 401
    assert r_wrong_pass.json()["detail"] == r_wrong_email.json()["detail"] == "Incorrect email or password"
    print("login enumeration protection ok")

    token1 = _login(user1["email"])
    token2 = _login(user2["email"])
    token_manager = _login(manager["email"])
    token_admin = _login(admin["email"])

    # /auth/me и 401
    assert client.get("/auth/me", headers=_auth(token1)).json()["email"] == user1["email"]
    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers=_auth("invalid.token.here")).status_code == 401
    print("me / 401 ok")

    # RBAC
    assert client.get("/users/", headers=_auth(token1)).status_code == 403
    assert client.get("/users/", headers=_auth(token_admin)).status_code == 200
    assert client.get("/reports/dashboard/kpi", headers=_auth(token1)).status_code == 403
    assert client.get("/reports/dashboard/kpi", headers=_auth(token_manager)).status_code == 200
    assert client.get("/stats/overview", headers=_auth(token1)).status_code == 403
    assert client.post("/categories/", json={"name": "RBAC test"}, headers=_auth(token1)).status_code == 403
    r_cat = client.post("/categories/", json={"name": f"RBAC-{SUFFIX}"}, headers=_auth(token_manager))
    assert r_cat.status_code == 201, r_cat.text
    print("RBAC (user/manager/admin) ok")

    # checkout: user_id из токена, поле в теле игнорируется
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.stock_quantity > 0).first()
        assert product is not None, "need a product with stock"
        product_id = product.id
    finally:
        db.close()
    r_checkout = client.post(
        "/orders/checkout",
        json={"user_id": user2["id"], "shipping_address": "Auth test address", "items": [{"product_id": product_id, "quantity": 1}]},
        headers=_auth(token1),
    )
    assert r_checkout.status_code == 201, r_checkout.text
    order = r_checkout.json()
    assert order["user_id"] == user1["id"], "user_id must come from token"
    print("checkout user_id from token ok")

    # IDOR
    assert client.get(f"/orders/{order['id']}", headers=_auth(token2)).status_code == 403
    assert client.get(f"/orders/{order['id']}", headers=_auth(token1)).status_code == 200
    assert client.get(f"/orders/{order['id']}", headers=_auth(token_admin)).status_code == 200
    r_list = client.get("/orders/", headers=_auth(token2))
    assert all(o["user_id"] == user2["id"] for o in r_list.json()["items"])
    assert client.post(f"/orders/{order['id']}/cancel", headers=_auth(token2)).status_code == 403
    print("IDOR protection ok")

    # Отзыв от имени текущего пользователя
    r_review = client.post(
        "/reviews/",
        json={"product_id": product_id, "user_id": user2["id"], "rating": 5, "comment": "auth test"},
        headers=_auth(token1),
    )
    assert r_review.status_code == 201, r_review.text
    assert r_review.json()["user_id"] == user1["id"]
    print("review user_id from token ok")

    # Блокировка is_active
    db = SessionLocal()
    try:
        u = db.query(User).filter(User.email == user2["email"]).first()
        u.is_active = 0
        db.commit()
    finally:
        db.close()
    assert client.post("/auth/login", json={"email": user2["email"], "password": PASSWORD}).status_code == 403
    assert client.get("/auth/me", headers=_auth(token2)).status_code == 403
    print("disabled account ok")

    print("\nALL AUTH TESTS PASSED")


if __name__ == "__main__":
    main()
