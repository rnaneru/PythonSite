from datetime import date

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
    user_id: int | None = Query(None, gt=0, description="Фильтр по пользователю"),
    min_rating: int | None = Query(None, ge=1, le=5, description="Рейтинг от"),
    max_rating: int | None = Query(None, ge=1, le=5, description="Рейтинг до"),
    product_name: str | None = Query(None, description="Название товара (JOIN)"),
    created_after: date | None = Query(None, description="Создан после даты"),
    created_before: date | None = Query(None, description="Создан до даты"),
    search: str | None = Query(
        None, min_length=2, max_length=100, description="Поиск по comment + товару"
    ),
    db: Session = Depends(get_db),
):
    """Список отзывов: фильтры → поиск → сортировка → пагинация."""
    return review_service.list_reviews(
        db,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
        product_id=product_id,
        user_id=user_id,
        min_rating=min_rating,
        max_rating=max_rating,
        product_name=product_name,
        created_after=created_after,
        created_before=created_before,
        search=search,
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
