from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.pagination import PaginatedResponse
from app.schemas.review import ReviewCreate, ReviewResponse, ReviewUpdate
from app.services import review_service

router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.post("/", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def create_review(review: ReviewCreate, db: Session = Depends(get_db)):
    """
    Создать отзыв о товаре.

    - **rating**: целое число от 1 до 5
    - **product_id** и **user_id**: должны существовать
    """
    return review_service.create_review(db, review)


@router.get("/", response_model=PaginatedResponse[ReviewResponse])
def list_reviews(
    page: int = Query(1, ge=1, description="Номер страницы"),
    per_page: int = Query(10, ge=1, le=100, description="Записей на странице"),
    sort_by: str = Query("id", description="Поле сортировки"),
    sort_order: str = Query(
        "asc", pattern="^(asc|desc)$", description="Порядок сортировки"
    ),
    product_id: int | None = Query(None, gt=0, description="Фильтр по товару"),
    db: Session = Depends(get_db),
):
    """Получить список отзывов с пагинацией, сортировкой и фильтром по товару."""
    return review_service.list_reviews(
        db,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
        product_id=product_id,
    )


@router.get("/{review_id}", response_model=ReviewResponse)
def get_review(review_id: int, db: Session = Depends(get_db)):
    """Получить отзыв по id. Если его нет — 404."""
    return review_service.get_review_or_404(db, review_id)


@router.put("/{review_id}", response_model=ReviewResponse)
def replace_review(
    review_id: int, review: ReviewCreate, db: Session = Depends(get_db)
):
    """Полностью заменить отзыв (PUT)."""
    return review_service.update_review(db, review_id, review, partial=False)


@router.patch("/{review_id}", response_model=ReviewResponse)
def update_review(
    review_id: int, review: ReviewUpdate, db: Session = Depends(get_db)
):
    """Частично обновить отзыв (PATCH)."""
    return review_service.update_review(db, review_id, review, partial=True)


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_review(review_id: int, db: Session = Depends(get_db)):
    """Удалить отзыв."""
    review_service.delete_review(db, review_id)
    return None
