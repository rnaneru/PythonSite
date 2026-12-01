from typing import Optional

from sqlalchemy.orm import Session

from app.models.category import Category
from app.repositories.base import CRUDRepository


class CategoryRepository(CRUDRepository[Category]):
    def __init__(self):
        super().__init__(Category)

    def list_filtered(
        self,
        db: Session,
        *,
        page: int,
        per_page: int,
        sort_by: str,
        sort_order: str,
        allowed_sort_fields: set[str],
        parent_id: Optional[int] = None,
        root_only: Optional[bool] = None,
        has_products: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> dict:
        filters = {}
        if parent_id is not None:
            filters["parent_id"] = parent_id

        conditions = []
        if root_only is True:
            conditions.append(Category.parent_id.is_(None))
        elif root_only is False:
            conditions.append(Category.parent_id.isnot(None))

        if has_products is True:
            # JOIN с коллекцией даёт дубликаты → distinct().
            joins, distinct = [Category.products], True
        elif has_products is False:
            joins, distinct = [], False
            conditions.append(~Category.products.any())
        else:
            joins, distinct = [], False

        if search:
            pattern = f"%{search}%"
            conditions.append(
                Category.name.ilike(pattern) | Category.description.ilike(pattern)
            )

        query = self.build_query(
            db, filters=filters, conditions=conditions, joins=joins, distinct=distinct
        )
        return self.paginate_query(
            query,
            page=page,
            per_page=per_page,
            sort_by=sort_by,
            sort_order=sort_order,
            allowed_sort_fields=allowed_sort_fields,
        )


category_repo = CategoryRepository()
