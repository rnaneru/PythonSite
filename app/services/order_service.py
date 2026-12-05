from decimal import Decimal

from sqlalchemy.orm import Session

from app.exceptions import (
    BadRequestError,
    BusinessError,
    InsufficientStockError,
    InvalidOrderStateError,
    NotFoundError,
)
from app.repositories.order_repository import OrderRepository

# Допустимые переходы статусов.
ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "Новый": {"Оплачен", "Отменён"},
    "pending": {"paid", "cancelled", "Оплачен", "Отменён"},
    "Оплачен": {"Отправлен", "Отменён"},
    "paid": {"shipped", "cancelled", "Отправлен", "Отменён"},
    "Отправлен": {"Доставлен", "Отменён"},
    "shipped": {"delivered", "cancelled", "Доставлен", "Отменён"},
}

CANCELLABLE_STATUSES = {"Новый", "pending", "Оплачен", "paid", "Отправлен", "shipped"}


def _calc_total(order) -> Decimal:
    total = Decimal("0.00")
    for item in order.items:
        total += Decimal(str(item.unit_price)) * item.quantity
    return total


def _serialize_order(order):
    # Pydantic from_attributes reads ORM object; total_amount is computed.
    order.total_amount = _calc_total(order)
    return order


class OrderService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = OrderRepository(db)

    def list_orders(self, *, page: int, per_page: int, user_id: int | None = None, status: str | None = None):
        items, total = self.repo.list(page=page, per_page=per_page, user_id=user_id, status=status)
        pages = (total + per_page - 1) // per_page if total > 0 else 0
        return {
            "items": [_serialize_order(o) for o in items],
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": pages,
        }

    def get_order(self, order_id: int):
        order = self.repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError("Order", order_id)
        return _serialize_order(order)

    def checkout(self, payload):
        """
        Оформление заказа (сложная бизнес-операция).

        Атомарно:
        - валидирует входные данные и пользователя;
        - блокирует строки товаров FOR UPDATE (защита от race condition);
        - проверяет наличие остатков;
        - создаёт order + order_items;
        - списывает остатки;
        - commit.
        При любой ошибке — rollback.
        """
        # --- Валидация до изменений ---
        if not payload.items:
            raise BadRequestError("Order must contain at least one item", field="items")

        merged: dict[int, int] = {}
        for item in payload.items:
            if item.quantity <= 0:
                raise BadRequestError("Quantity must be positive", field="quantity")
            merged[item.product_id] = merged.get(item.product_id, 0) + item.quantity

        user = self.repo.get_user(payload.user_id)
        if user is None:
            raise NotFoundError("User", payload.user_id)

        try:
            # --- Блокировка товаров (пессимистичная) ---
            products = self.repo.get_products_for_update(list(merged.keys()))
            products_by_id = {p.id: p for p in products}

            # Проверка существования и остатков
            for product_id, quantity in merged.items():
                product = products_by_id.get(product_id)
                if product is None:
                    raise NotFoundError("Product", product_id)
                if product.stock_quantity < quantity:
                    raise InsufficientStockError(
                        product_id=product_id,
                        requested=quantity,
                        available=product.stock_quantity,
                    )

            # --- Бизнес-операция ---
            order = self.repo.create_order(
                user_id=payload.user_id,
                shipping_address=payload.shipping_address.strip(),
                status="Новый",
            )

            for product_id, quantity in merged.items():
                product = products_by_id[product_id]
                self.repo.add_item(
                    order_id=order.id,
                    product_id=product_id,
                    quantity=quantity,
                    unit_price=product.price,  # цена фиксируется на момент заказа
                )
                product.stock_quantity -= quantity

            # --- Фиксация транзакции ---
            self.db.commit()

            # --- Побочный эффект после commit (безопасно) ---
            # В реальном проекте здесь отправка email/уведомления.
            print(f"[order] created order_id={order.id} user_id={order.user_id} items={len(merged)}")

            created = self.repo.get_by_id(order.id)
            if created is None:
                raise BusinessError("Order was created but could not be loaded", error_code="ORDER_LOAD_ERROR")
            return _serialize_order(created)

        except (BadRequestError, NotFoundError, BusinessError):
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            raise

    def update_status(self, order_id: int, new_status: str):
        """Смена статуса заказа с валидацией перехода (транзакционно)."""
        new_status = new_status.strip()
        if not new_status:
            raise BadRequestError("Status is required", field="status")

        try:
            order = self.repo.get_by_id_for_update(order_id)
            if order is None:
                raise NotFoundError("Order", order_id)

            current = order.status
            if current == new_status:
                return _serialize_order(order)

            allowed = ALLOWED_TRANSITIONS.get(current, set())
            if new_status not in allowed:
                raise InvalidOrderStateError(order_id=order_id, current_status=current, target_status=new_status)

            # Отмена заказа: возвращаем товар на склад.
            if new_status in {"Отменён", "cancelled"}:
                self._restore_stock_for_order(order)

            order.status = new_status
            self.db.commit()
            print(f"[order] status_changed order_id={order_id} {current} -> {new_status}")
            refreshed = self.repo.get_by_id(order_id)
            return _serialize_order(refreshed)

        except (BadRequestError, NotFoundError, BusinessError):
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            raise

    def cancel(self, order_id: int):
        """Явная отмена заказа (удобный endpoint)."""
        return self.update_status(order_id, "Отменён")

    def _restore_stock_for_order(self, order):
        """Возврат остатков при отмене. Вызывать внутри активной транзакции."""
        if order.status in {"Отменён", "cancelled"}:
            return
        if order.status not in CANCELLABLE_STATUSES:
            raise InvalidOrderStateError(order.id, order.status, "Отменён")

        product_ids = [item.product_id for item in order.items]
        products = self.repo.get_products_for_update(product_ids)
        products_by_id = {p.id: p for p in products}
        for item in order.items:
            product = products_by_id.get(item.product_id)
            if product is None:
                raise NotFoundError("Product", item.product_id)
            product.stock_quantity += item.quantity
