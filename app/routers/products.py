from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import ROLE_MANAGER, require_role
from app.database import get_db
from app.models.user import User
from app.schemas.pagination import PaginatedResponse
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from app.services import product_service

router = APIRouter(prefix="/products", tags=["products"])


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    product: ProductCreate,
    current_user: User = Depends(require_role(ROLE_MANAGER)),
    db: Session = Depends(get_db),
):
    """
    Создать новый товар.

    - **category_id**: категория должна существовать
    - **price**: положительное число, 2 знака после запятой
    """
    return product_service.create_product(db, product)


@router.get("/", response_model=PaginatedResponse[ProductResponse])
def list_products(
    page: int = Query(1, ge=1, description="Номер страницы"),
    per_page: int = Query(10, ge=1, le=100, description="Записей на странице"),
    sort_by: str = Query("id", description="Поле сортировки"),
    sort_order: str = Query(
        "asc", pattern="^(asc|desc)$", description="Порядок сортировки"
    ),
    # Фильтры: точное совпадение, диапазоны, связь.
    category_id: int | None = Query(None, gt=0, description="Фильтр по категории"),
    category_name: str | None = Query(None, description="Категория по названию (JOIN)"),
    min_price: Decimal | None = Query(None, gt=0, description="Цена от"),
    max_price: Decimal | None = Query(None, gt=0, description="Цена до"),
    in_stock: bool | None = Query(None, description="Только в наличии / только нет"),
    created_after: date | None = Query(None, description="Создан после даты"),
    created_before: date | None = Query(None, description="Создан до даты"),
    # Поиск по name + description через ILIKE.
    search: str | None = Query(None, min_length=2, max_length=100, description="Поиск"),
    db: Session = Depends(get_db),
):
    """Список товаров: фильтры → поиск → сортировка → пагинация."""
    return product_service.list_products(
        db,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
        category_id=category_id,
        category_name=category_name,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
        created_after=created_after,
        created_before=created_before,
        search=search,
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Получить товар по id. Если его нет — 404."""
    return product_service.get_product_or_404(db, product_id)


@router.put("/{product_id}", response_model=ProductResponse)
def replace_product(
    product_id: int,
    product: ProductCreate,
    current_user: User = Depends(require_role(ROLE_MANAGER)),
    db: Session = Depends(get_db),
):
    """Полностью заменить товар (PUT)."""
    return product_service.update_product(db, product_id, product, partial=False)


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product: ProductUpdate,
    current_user: User = Depends(require_role(ROLE_MANAGER)),
    db: Session = Depends(get_db),
):
    """Частично обновить товар (PATCH)."""
    return product_service.update_product(db, product_id, product, partial=True)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    current_user: User = Depends(require_role(ROLE_MANAGER)),
    db: Session = Depends(get_db),
):
    """Удалить товар. Если он есть в заказах — 400."""
    product_service.delete_product(db, product_id)
    return None
