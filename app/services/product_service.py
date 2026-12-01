from typing import Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import BadRequestError, NotFoundError
from app.models.product import Product
from app.repositories.category_repository import category_repo
from app.repositories.product_repository import product_repo
from app.schemas.product import ProductCreate, ProductUpdate

ALLOWED_SORT_FIELDS = {
    "id",
    "name",
    "price",
    "stock_quantity",
    "category_id",
    "created_at",
}


def get_product_or_404(db: Session, product_id: int) -> Product:
    product = product_repo.get(db, product_id)
    if product is None:
        raise NotFoundError("Product", product_id)
    return product


def _ensure_category_exists(db: Session, category_id: int) -> None:
    if category_repo.get(db, category_id) is None:
        raise NotFoundError("Category", category_id)


def list_products(
    db: Session,
    *,
    page: int,
    per_page: int,
    sort_by: str,
    sort_order: str,
    category_id: Optional[int] = None,
) -> dict:
    filters = None
    if category_id is not None:
        _ensure_category_exists(db, category_id)
        filters = {"category_id": category_id}

    return product_repo.paginate(
        db,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
        allowed_sort_fields=ALLOWED_SORT_FIELDS,
        filters=filters,
    )


def create_product(db: Session, data: ProductCreate) -> Product:
    payload = data.model_dump()
    _ensure_category_exists(db, payload["category_id"])
    try:
        return product_repo.create(db, payload)
    except IntegrityError:
        raise BadRequestError("Не удалось создать товар")


def update_product(
    db: Session, product_id: int, data: ProductCreate | ProductUpdate, *, partial: bool
) -> Product:
    product = get_product_or_404(db, product_id)
    changes = data.model_dump(exclude_unset=True) if partial else data.model_dump()
    if "category_id" in changes:
        _ensure_category_exists(db, changes["category_id"])
    try:
        return product_repo.update(db, product, changes)
    except IntegrityError:
        raise BadRequestError("Не удалось обновить товар")


def delete_product(db: Session, product_id: int) -> None:
    product = get_product_or_404(db, product_id)
    try:
        product_repo.delete(db, product)
    except IntegrityError:
        raise BadRequestError("Нельзя удалить товар: он используется в заказах")
