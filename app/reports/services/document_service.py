"""Печатные формы: счёт по заказу (PDF)."""

from decimal import Decimal
from io import BytesIO

from sqlalchemy.orm import Session, joinedload, selectinload

from app.exceptions import NotFoundError
from app.models.order import Order
from app.models.order_item import OrderItem
from app.reports.generators.pdf_generator import PDFGenerator


class DocumentService:
    def __init__(self, db: Session):
        self.db = db
        self.pdf_generator = PDFGenerator()

    def generate_invoice_pdf(self, order_id: int) -> BytesIO:
        # Eager loading: иначе N+1 (позиции и товар каждой позиции — отдельными запросами).
        order = (
            self.db.query(Order)
            .options(
                joinedload(Order.user),
                selectinload(Order.items).joinedload(OrderItem.product),
            )
            .filter(Order.id == order_id)
            .first()
        )
        if order is None:
            raise NotFoundError("Order", order_id)

        total = sum(
            (Decimal(str(item.unit_price)) * item.quantity for item in order.items),
            Decimal("0.00"),
        )
        context = {
            "order": order,
            "customer": order.user,
            "items": order.items,
            "total": total,
        }
        return self.pdf_generator.generate_from_template("invoice.html", context)
