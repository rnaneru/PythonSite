from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import ROLE_MANAGER, require_role
from app.database import get_db
from app.models.user import User
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from app.schemas.pagination import PaginatedResponse
from app.services import category_service

router = APIRouter(prefix="/categories", tags=["categories"])


@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    category: CategoryCreate,
    current_user: User = Depends(require_role(ROLE_MANAGER)),
    db: Session = Depends(get_db),
):
    """
    Создать новую категорию.

    - **name**: название категории
    - **parent_id**: id родительской категории (необязательно)
    """
    return category_service.create_category(db, category)


@router.get("/", response_model=PaginatedResponse[CategoryResponse])
def list_categories(
    page: int = Query(1, ge=1, description="Номер страницы"),
    per_page: int = Query(10, ge=1, le=100, description="Записей на странице"),
    sort_by: str = Query("id", description="Поле сортировки"),
    sort_order: str = Query(
        "asc", pattern="^(asc|desc)$", description="Порядок сортировки"
    ),
    parent_id: int | None = Query(None, gt=0, description="Дочерние категории"),
    root_only: bool | None = Query(None, description="Только корневые категории"),
    has_products: bool | None = Query(None, description="Есть/нет товары (JOIN)"),
    search: str | None = Query(
        None, min_length=2, max_length=100, description="Поиск по name + description"
    ),
    db: Session = Depends(get_db),
):
    """Список категорий: фильтры → поиск → сортировка → пагинация."""
    return category_service.list_categories(
        db,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
        parent_id=parent_id,
        root_only=root_only,
        has_products=has_products,
        search=search,
    )


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: int, db: Session = Depends(get_db)):
    """Получить категорию по id. Если её нет — 404."""
    return category_service.get_category_or_404(db, category_id)


@router.put("/{category_id}", response_model=CategoryResponse)
def replace_category(
    category_id: int,
    category: CategoryCreate,
    current_user: User = Depends(require_role(ROLE_MANAGER)),
    db: Session = Depends(get_db),
):
    """Полностью заменить категорию (PUT)."""
    return category_service.update_category(db, category_id, category, partial=False)


@router.patch("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    category: CategoryUpdate,
    current_user: User = Depends(require_role(ROLE_MANAGER)),
    db: Session = Depends(get_db),
):
    """Частично обновить категорию (PATCH)."""
    return category_service.update_category(db, category_id, category, partial=True)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    current_user: User = Depends(require_role(ROLE_MANAGER)),
    db: Session = Depends(get_db),
):
    """Удалить категорию. Если есть товары — 400."""
    category_service.delete_category(db, category_id)
    return None
