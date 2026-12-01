from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column("orderid", Integer, primary_key=True)
    user_id = Column(
        "userid",
        Integer,
        ForeignKey("users.userid", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status = Column("status", String(50), default="Новый", index=True)
    shipping_address = Column("shippingaddress", Text, nullable=False)
    created_at = Column("createdat", DateTime, default=datetime.utcnow)

    __table_args__ = (Index("idx_orders_status_date", "status", "createdat"),)

    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", passive_deletes=True)

    def __repr__(self) -> str:
        return f"<Order(id={self.id}, status={self.status!r})>"
