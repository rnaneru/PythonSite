from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import ROLE_HIERARCHY, ROLE_MANAGER, get_current_user, role_level
from app.database import get_db
from app.exceptions import ForbiddenError
from app.models.user import User
from app.schemas.order import OrderCheckout, OrderListResponse, OrderRead, OrderStatusUpdate
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])


def _check_order_access(order, current_user: User) -> None:
    """Заказ доступен владельцу и manager/admin (ПЗ 13: защита от IDOR)."""
    if order.user_id != current_user.id and role_level(current_user) < ROLE_HIERARCHY[ROLE_MANAGER]:
        raise ForbiddenError("Not authorized to access this order")


@router.get("/", response_model=OrderListResponse)
def list_orders(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    user_id: int | None = Query(None, ge=1),
    status: str | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Список заказов: manager/admin видят все, обычный user — только свои."""
    if role_level(current_user) < ROLE_HIERARCHY[ROLE_MANAGER]:
        user_id = current_user.id
    return OrderService(db).list_orders(page=page, per_page=per_page, user_id=user_id, status=status)


@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = OrderService(db).get_order(order_id)
    _check_order_access(order, current_user)
    return order


@router.post("/checkout", response_model=OrderRead, status_code=201)
def checkout_order(
    payload: OrderCheckout,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Бизнес-операция оформления заказа.

    user_id берётся из токена, не из тела запроса.
    Транзакционно: проверка пользователя/товаров/остатков, блокировка строк товаров,
    создание заказа и позиций, списание остатков. При нехватке товара — ошибка и rollback.
    """
    return OrderService(db).checkout(payload, current_user.id)


@router.patch("/{order_id}/status", response_model=OrderRead)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Смена статуса с валидацией перехода. При отмене — возврат остатков на склад."""
    service = OrderService(db)
    _check_order_access(service.get_order(order_id), current_user)
    return service.update_status(order_id, payload.status)


@router.post("/{order_id}/cancel", response_model=OrderRead)
def cancel_order(order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Отмена заказа (отдельный удобный endpoint)."""
    service = OrderService(db)
    _check_order_access(service.get_order(order_id), current_user)
    return service.cancel(order_id)
