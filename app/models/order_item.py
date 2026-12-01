from sqlalchemy import Column, ForeignKey, Integer, Numeric
from sqlalchemy.orm import relationship

from app.database import Base


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column("orderitemid", Integer, primary_key=True)
    order_id = Column(
        "orderid",
        Integer,
        ForeignKey("orders.orderid", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    product_id = Column(
        "productid",
        Integer,
        ForeignKey("products.productid", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    quantity = Column("quantity", Integer, nullable=False)
    # Цена фиксируется на момент покупки: менять цену товара в каталоге нельзя.
    unit_price = Column("unitprice", Numeric(10, 2), nullable=False)

    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")

    def __repr__(self) -> str:
        return f"<OrderItem(id={self.id}, quantity={self.quantity})>"
