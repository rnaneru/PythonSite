from app.models.category import Category
from app.repositories.base import CRUDRepository


class CategoryRepository(CRUDRepository[Category]):
    def __init__(self):
        super().__init__(Category)


category_repo = CategoryRepository()
