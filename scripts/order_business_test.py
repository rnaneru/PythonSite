"""
ПЗ 10: проверка бизнес-операции оформления/отмены заказа.

Проверяет:
- checkout создаёт заказ и списывает остатки (транзакция);
- повторный checkout с превышением остатка даёт INSUFFICIENT_STOCK;
- cancel возвращает остатки и меняет статус;
- повторная отмена даёт INVALID_ORDER_STATE.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.database import SessionLocal  # noqa: E402
from app.exceptions import BusinessError  # noqa: E402
from app.models import Product, User  # noqa: E402
from app.schemas.order import OrderCheckout, OrderItemCreate  # noqa: E402
from app.services.order_service import OrderService  # noqa: E402


def main():
    db = SessionLocal()
    try:
        product = db.query(Product).order_by(Product.id.asc()).first()
        user = db.query(User).order_by(User.id.asc()).first()
        if not product or not user:
            raise SystemExit("Need at least one product and one user in DB")
        if product.stock_quantity < 1:
            raise SystemExit(f"Product {product.id} has no stock for test")

        product_id = product.id
        user_id = user.id
        stock_before = product.stock_quantity
        print(f"using product_id={product_id} stock_before={stock_before} user_id={user_id}")
    finally:
        db.close()

    # 1) Checkout
    db = SessionLocal()
    try:
        svc = OrderService(db)
        order = svc.checkout(
            OrderCheckout(
                user_id=user_id,
                shipping_address="Test address, business logic check",
                items=[OrderItemCreate(product_id=product_id, quantity=1)],
            )
        )
        order_id = order.id
        print(f"checkout ok: order_id={order_id} status={order.status} total={order.total_amount}")
    finally:
        db.close()

    # Stock decreased
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        assert product.stock_quantity == stock_before - 1
        print(f"stock decreased ok: {stock_before} -> {product.stock_quantity}")
    finally:
        db.close()

    # 2) Insufficient stock
    db = SessionLocal()
    try:
        svc = OrderService(db)
        try:
            svc.checkout(
                OrderCheckout(
                    user_id=user_id,
                    shipping_address="Test address, too much",
                    items=[OrderItemCreate(product_id=product_id, quantity=999999)],
                )
            )
            raise SystemExit("ERROR: checkout should have failed")
        except BusinessError as e:
            assert e.error_code == "INSUFFICIENT_STOCK"
            print(f"insufficient stock error ok: {e.error_code}")
    finally:
        db.close()

    # 3) Cancel
    db = SessionLocal()
    try:
        svc = OrderService(db)
        cancelled = svc.cancel(order_id)
        assert cancelled.status == "Отменён"
        print("cancel ok")
    finally:
        db.close()

    # Stock restored
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        assert product.stock_quantity == stock_before
        print(f"stock restored ok: {product.stock_quantity}")
    finally:
        db.close()

    # 4) Invalid transition
    db = SessionLocal()
    try:
        svc = OrderService(db)
        try:
            svc.cancel(order_id)
            raise SystemExit("ERROR: second cancel should have failed")
        except BusinessError as e:
            assert e.error_code == "INVALID_ORDER_STATE"
            print(f"invalid transition ok: {e.error_code}")
    finally:
        db.close()

    print("ALL ORDER BUSINESS TESTS PASSED")


if __name__ == "__main__":
    main()
