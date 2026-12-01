from datetime import datetime

from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, Index, Integer, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 5", name="reviews_rating_check"),
        Index("idx_reviews_product_rating", "productid", "rating"),
    )

    id = Column("reviewid", Integer, primary_key=True)
    product_id = Column(
        "productid",
        Integer,
        ForeignKey("products.productid", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = Column(
        "userid",
        Integer,
        ForeignKey("users.userid", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    rating = Column("rating", Integer, nullable=False, index=True)
    comment = Column("comment", Text)
    created_at = Column("createdat", DateTime, default=datetime.utcnow, index=True)

    product = relationship("Product", back_populates="reviews")
    user = relationship("User", back_populates="reviews")

    def __repr__(self) -> str:
        return f"<Review(id={self.id}, rating={self.rating})>"
