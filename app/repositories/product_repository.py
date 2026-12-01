from sqlalchemy.orm import Session

from app.models.product import Product
from app.repositories.base import CRUDRepository


class ProductRepository(CRUDRepository[Product]):
    def __init__(self):
        super().__init__(Product)

    def list_by_category(
        self, db: Session, category_id: int, skip: int, limit: int
    ) -> list[Product]:
        return (
            db.query(Product)
            .filter(Product.category_id == category_id)
            .offset(skip)
            .limit(limit)
            .all()
        )


product_repo = ProductRepository()
