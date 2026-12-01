from typing import Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import BadRequestError, NotFoundError
from app.models.review import Review
from app.repositories.product_repository import product_repo
from app.repositories.review_repository import review_repo
from app.repositories.user_repository import user_repo
from app.schemas.review import ReviewCreate, ReviewUpdate

ALLOWED_SORT_FIELDS = {"id", "product_id", "user_id", "rating", "created_at"}


def get_review_or_404(db: Session, review_id: int) -> Review:
    review = review_repo.get(db, review_id)
    if review is None:
        raise NotFoundError("Review", review_id)
    return review


def _ensure_product_exists(db: Session, product_id: int) -> None:
    if product_repo.get(db, product_id) is None:
        raise NotFoundError("Product", product_id)


def _ensure_user_exists(db: Session, user_id: int) -> None:
    if user_repo.get(db, user_id) is None:
        raise NotFoundError("User", user_id)


def list_reviews(
    db: Session,
    *,
    page: int,
    per_page: int,
    sort_by: str,
    sort_order: str,
    product_id: Optional[int] = None,
) -> dict:
    filters = None
    if product_id is not None:
        _ensure_product_exists(db, product_id)
        filters = {"product_id": product_id}

    return review_repo.paginate(
        db,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
        allowed_sort_fields=ALLOWED_SORT_FIELDS,
        filters=filters,
    )


def create_review(db: Session, data: ReviewCreate) -> Review:
    payload = data.model_dump()
    _ensure_product_exists(db, payload["product_id"])
    _ensure_user_exists(db, payload["user_id"])
    try:
        return review_repo.create(db, payload)
    except IntegrityError:
        raise BadRequestError("Не удалось создать отзыв")


def update_review(
    db: Session, review_id: int, data: ReviewCreate | ReviewUpdate, *, partial: bool
) -> Review:
    review = get_review_or_404(db, review_id)
    changes = data.model_dump(exclude_unset=True) if partial else data.model_dump()
    # product_id и user_id намеренно нельзя менять: отзыв принадлежит покупке.
    changes.pop("product_id", None)
    changes.pop("user_id", None)
    try:
        return review_repo.update(db, review, changes)
    except IntegrityError:
        raise BadRequestError("Не удалось обновить отзыв")


def delete_review(db: Session, review_id: int) -> None:
    review = get_review_or_404(db, review_id)
    try:
        review_repo.delete(db, review)
    except IntegrityError:
        raise BadRequestError("Не удалось удалить отзыв")
