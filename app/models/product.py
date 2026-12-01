from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Product(Base):
    __tablename__ = "products"

    # Индексы для частых фильтров/сортировок из ПЗ 6 (см. migrations/006_*.sql).
    __table_args__ = (
        Index("idx_products_category_price", "categoryid", "price"),
        Index("idx_products_created_at", "createdat"),
    )

    id = Column("productid", Integer, primary_key=True)
    category_id = Column(
        "categoryid",
        Integer,
        ForeignKey("categories.categoryid", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    name = Column("name", String(200), nullable=False, index=True)
    description = Column("description", Text)
    # Деньги храним в Numeric, а не Float — см. типичные ошибки на слайде 12.
    price = Column("price", Numeric(10, 2), nullable=False, index=True)
    stock_quantity = Column("stockquantity", Integer, default=0)
    image_url = Column("imageurl", String(255))
    created_at = Column("createdat", DateTime, default=datetime.utcnow)

    category = relationship("Category", back_populates="products")
    order_items = relationship(
        "OrderItem", back_populates="product", passive_deletes=True
    )
    reviews = relationship("Review", back_populates="product", passive_deletes=True)

    def __repr__(self) -> str:
        return f"<Product(id={self.id}, name={self.name!r})>"
