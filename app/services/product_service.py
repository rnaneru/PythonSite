from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.product import Product
from app.repositories.category_repository import category_repo
from app.repositories.product_repository import product_repo
from app.schemas.product import ProductCreate, ProductUpdate


def get_product_or_404(db: Session, product_id: int) -> Product:
    product = product_repo.get(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    return product


def _ensure_category_exists(db: Session, category_id: int) -> None:
    if category_repo.get(db, category_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )


def list_products(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    category_id: Optional[int] = None,
) -> List[Product]:
    if category_id is None:
        return product_repo.list(db, skip=skip, limit=limit)

    _ensure_category_exists(db, category_id)
    return product_repo.list_by_category(db, category_id, skip, limit)


def create_product(db: Session, data: ProductCreate) -> Product:
    payload = data.model_dump()
    _ensure_category_exists(db, payload["category_id"])
    try:
        return product_repo.create(db, payload)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не удалось создать товар",
        )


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
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не удалось обновить товар",
        )


def delete_product(db: Session, product_id: int) -> None:
    product = get_product_or_404(db, product_id)
    try:
        product_repo.delete(db, product)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя удалить товар: он используется в заказах",
        )
