from sqlalchemy.orm import Session

from app.models.review import Review
from app.repositories.base import CRUDRepository


class ReviewRepository(CRUDRepository[Review]):
    def __init__(self):
        super().__init__(Review)

    def list_by_product(
        self, db: Session, product_id: int, skip: int, limit: int
    ) -> list[Review]:
        return (
            db.query(Review)
            .filter(Review.product_id == product_id)
            .offset(skip)
            .limit(limit)
            .all()
        )


review_repo = ReviewRepository()
