from app.models.product import Product
from app.repositories.base import CRUDRepository


class ProductRepository(CRUDRepository[Product]):
    def __init__(self):
        super().__init__(Product)


product_repo = ProductRepository()
