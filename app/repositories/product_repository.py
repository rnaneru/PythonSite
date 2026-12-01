from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.product import Product
from app.repositories.base import CRUDRepository


class ProductRepository(CRUDRepository[Product]):
    def __init__(self):
        super().__init__(Product)

    def list_filtered(
        self,
        db: Session,
        *,
        page: int,
        per_page: int,
        sort_by: str,
        sort_order: str,
        allowed_sort_fields: set[str],
        category_id: Optional[int] = None,
        category_name: Optional[str] = None,
        min_price: Optional[Decimal] = None,
        max_price: Optional[Decimal] = None,
        in_stock: Optional[bool] = None,
        created_after: Optional[date] = None,
        created_before: Optional[date] = None,
        search: Optional[str] = None,
    ) -> dict:
        """Фильтры (точный, диапазон, по связи) + ILIKE-поиск + пагинация."""
        filters = {}
        if category_id is not None:
            filters["category_id"] = category_id

        conditions = []
        if min_price is not None:
            conditions.append(Product.price >= min_price)
        if max_price is not None:
            conditions.append(Product.price <= max_price)
        if in_stock is True:
            conditions.append(Product.stock_quantity > 0)
        elif in_stock is False:
            conditions.append(Product.stock_quantity == 0)
        if created_after is not None:
            conditions.append(Product.created_at >= created_after)
        if created_before is not None:
            conditions.append(Product.created_at <= created_before)

        # Поиск по двум текстовым полям, регистронезависимо (PostgreSQL ILIKE).
        if search:
            pattern = f"%{search}%"
            conditions.append(
                Product.name.ilike(pattern) | Product.description.ilike(pattern)
            )

        joins = [Product.category] if category_name else []
        if category_name:
            conditions.append(Category.name == category_name)

        query = self.build_query(
            db, filters=filters, conditions=conditions, joins=joins
        )
        return self.paginate_query(
            query,
            page=page,
            per_page=per_page,
            sort_by=sort_by,
            sort_order=sort_order,
            allowed_sort_fields=allowed_sort_fields,
        )


product_repo = ProductRepository()
