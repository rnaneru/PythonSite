from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.order import OrderCheckout, OrderListResponse, OrderRead, OrderStatusUpdate
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("/", response_model=OrderListResponse)
def list_orders(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    user_id: int | None = Query(None, ge=1),
    status: str | None = Query(None),
    db: Session = Depends(get_db),
):
    """Список заказов с пагинацией и фильтрами."""
    return OrderService(db).list_orders(page=page, per_page=per_page, user_id=user_id, status=status)


@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: int, db: Session = Depends(get_db)):
    return OrderService(db).get_order(order_id)


@router.post("/checkout", response_model=OrderRead, status_code=201)
def checkout_order(payload: OrderCheckout, db: Session = Depends(get_db)):
    """
    Бизнес-операция оформления заказа.

    Транзакционно: проверка пользователя/товаров/остатков, блокировка строк товаров,
    создание заказа и позиций, списание остатков. При нехватке товара — ошибка и rollback.
    """
    return OrderService(db).checkout(payload)


@router.patch("/{order_id}/status", response_model=OrderRead)
def update_order_status(order_id: int, payload: OrderStatusUpdate, db: Session = Depends(get_db)):
    """Смена статуса с валидацией перехода. При отмене — возврат остатков на склад."""
    return OrderService(db).update_status(order_id, payload.status)


@router.post("/{order_id}/cancel", response_model=OrderRead)
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    """Отмена заказа (отдельный удобный endpoint)."""
    return OrderService(db).cancel(order_id)
