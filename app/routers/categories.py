from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from app.services import category_service

router = APIRouter(prefix="/categories", tags=["categories"])


@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(category: CategoryCreate, db: Session = Depends(get_db)):
    """
    Создать новую категорию.

    - **name**: название категории
    - **parent_id**: id родительской категории (необязательно)
    """
    return category_service.create_category(db, category)


@router.get("/", response_model=list[CategoryResponse])
def list_categories(
    skip: int = Query(0, ge=0, description="Сколько записей пропустить"),
    limit: int = Query(10, ge=1, le=100, description="Сколько записей вернуть"),
    db: Session = Depends(get_db),
):
    """Получить список категорий с пагинацией."""
    return category_service.list_categories(db, skip, limit)


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: int, db: Session = Depends(get_db)):
    """Получить категорию по id. Если её нет — 404."""
    return category_service.get_category_or_404(db, category_id)


@router.put("/{category_id}", response_model=CategoryResponse)
def replace_category(
    category_id: int, category: CategoryCreate, db: Session = Depends(get_db)
):
    """Полностью заменить категорию (PUT)."""
    return category_service.update_category(db, category_id, category, partial=False)


@router.patch("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int, category: CategoryUpdate, db: Session = Depends(get_db)
):
    """Частично обновить категорию (PATCH)."""
    return category_service.update_category(db, category_id, category, partial=True)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    """Удалить категорию. Если есть товары — 400."""
    category_service.delete_category(db, category_id)
    return None
