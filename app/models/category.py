from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column("categoryid", Integer, primary_key=True)
    parent_id = Column(
        "parentcategoryid",
        Integer,
        ForeignKey("categories.categoryid", ondelete="SET NULL"),
        nullable=True,
    )
    name = Column("name", String(100), nullable=False, index=True)
    description = Column("description", Text)

    # Самопересекающаяся связь: категория может иметь родителя и много детей.
    parent = relationship("Category", remote_side=[id], back_populates="children")
    children = relationship(
        "Category", back_populates="parent", passive_deletes=True
    )
    products = relationship(
        "Product", back_populates="category", passive_deletes=True
    )

    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name={self.name!r})>"
