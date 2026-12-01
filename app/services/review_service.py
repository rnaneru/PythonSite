from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.review import Review
from app.repositories.product_repository import product_repo
from app.repositories.review_repository import review_repo
from app.repositories.user_repository import user_repo
from app.schemas.review import ReviewCreate, ReviewUpdate


def get_review_or_404(db: Session, review_id: int) -> Review:
    review = review_repo.get(db, review_id)
    if review is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Review not found"
        )
    return review


def _ensure_product_exists(db: Session, product_id: int) -> None:
    if product_repo.get(db, product_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )


def _ensure_user_exists(db: Session, user_id: int) -> None:
    if user_repo.get(db, user_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )


def list_reviews(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    product_id: Optional[int] = None,
) -> List[Review]:
    if product_id is None:
        return review_repo.list(db, skip=skip, limit=limit)

    _ensure_product_exists(db, product_id)
    return review_repo.list_by_product(db, product_id, skip, limit)


def create_review(db: Session, data: ReviewCreate) -> Review:
    payload = data.model_dump()
    _ensure_product_exists(db, payload["product_id"])
    _ensure_user_exists(db, payload["user_id"])
    try:
        return review_repo.create(db, payload)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не удалось создать отзыв",
        )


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
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не удалось обновить отзыв",
        )


def delete_review(db: Session, review_id: int) -> None:
    review = get_review_or_404(db, review_id)
    try:
        review_repo.delete(db, review)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не удалось удалить отзыв",
        )
