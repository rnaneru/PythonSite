from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.review import Review
from app.repositories.base import CRUDRepository


class ReviewRepository(CRUDRepository[Review]):
    def __init__(self):
        super().__init__(Review)

    def list_filtered(
        self,
        db: Session,
        *,
        page: int,
        per_page: int,
        sort_by: str,
        sort_order: str,
        allowed_sort_fields: set[str],
        product_id: Optional[int] = None,
        user_id: Optional[int] = None,
        min_rating: Optional[int] = None,
        max_rating: Optional[int] = None,
        product_name: Optional[str] = None,
        created_after: Optional[date] = None,
        created_before: Optional[date] = None,
        search: Optional[str] = None,
    ) -> dict:
        filters = {}
        if product_id is not None:
            filters["product_id"] = product_id
        if user_id is not None:
            filters["user_id"] = user_id

        conditions = []
        if min_rating is not None:
            conditions.append(Review.rating >= min_rating)
        if max_rating is not None:
            conditions.append(Review.rating <= max_rating)
        if created_after is not None:
            conditions.append(Review.created_at >= created_after)
        if created_before is not None:
            conditions.append(Review.created_at <= created_before)

        # JOIN по связи: отзывы конкретного товара по его названию.
        joins = [Review.product] if product_name or search else []
        if product_name:
            conditions.append(Product.name == product_name)
        if search:
            pattern = f"%{search}%"
            conditions.append(
                Review.comment.ilike(pattern) | Product.name.ilike(pattern)
            )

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


review_repo = ReviewRepository()
