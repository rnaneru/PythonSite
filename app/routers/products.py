from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.pagination import PaginatedResponse
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from app.services import product_service

router = APIRouter(prefix="/products", tags=["products"])


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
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
    category_id: int | None = Query(None, gt=0, description="Фильтр по категории"),
    db: Session = Depends(get_db),
):
    """Получить список товаров с пагинацией, сортировкой и фильтром по категории."""
    return product_service.list_products(
        db,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
        category_id=category_id,
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Получить товар по id. Если его нет — 404."""
    return product_service.get_product_or_404(db, product_id)


@router.put("/{product_id}", response_model=ProductResponse)
def replace_product(
    product_id: int, product: ProductCreate, db: Session = Depends(get_db)
):
    """Полностью заменить товар (PUT)."""
    return product_service.update_product(db, product_id, product, partial=False)


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int, product: ProductUpdate, db: Session = Depends(get_db)
):
    """Частично обновить товар (PATCH)."""
    return product_service.update_product(db, product_id, product, partial=True)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Удалить товар. Если он есть в заказах — 400."""
    product_service.delete_product(db, product_id)
    return None
