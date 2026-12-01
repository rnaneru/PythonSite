from app.models.review import Review
from app.repositories.base import CRUDRepository


class ReviewRepository(CRUDRepository[Review]):
    def __init__(self):
        super().__init__(Review)


review_repo = ReviewRepository()
