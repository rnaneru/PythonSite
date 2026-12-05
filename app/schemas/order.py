from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class OrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=1000)


class OrderCheckout(BaseModel):
    """Запрос на оформление заказа (бизнес-операция)."""

    user_id: int = Field(gt=0)
    shipping_address: str = Field(min_length=5, max_length=500)
    items: list[OrderItemCreate] = Field(min_length=1)


class OrderStatusUpdate(BaseModel):
    status: str = Field(min_length=1, max_length=50)


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: Decimal


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: str
    shipping_address: str
    created_at: datetime
    items: list[OrderItemRead] = []
    total_amount: Decimal = Decimal("0.00")


class OrderListResponse(BaseModel):
    items: list[OrderRead]
    total: int
    page: int
    per_page: int
    total_pages: int
