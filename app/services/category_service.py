from typing import List

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.category import Category
from app.repositories.category_repository import category_repo
from app.schemas.category import CategoryCreate, CategoryUpdate


def get_category_or_404(db: Session, category_id: int) -> Category:
    category = category_repo.get(db, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )
    return category


def list_categories(db: Session, skip: int = 0, limit: int = 10) -> List[Category]:
    return category_repo.list(db, skip=skip, limit=limit)


def _ensure_valid_parent(
    db: Session, category_id: int | None, parent_id: int | None
) -> None:
    """Проверяем родителя и защищаем иерархию от циклов."""
    if parent_id is None:
        return

    if category_id is not None and parent_id == category_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Категория не может быть своим родителем",
        )

    parent = category_repo.get(db, parent_id)
    if parent is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Parent category not found"
        )

    seen: set[int] = set()
    current = parent
    while current is not None:
        if category_id is not None and current.id == category_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Обнаружен цикл в иерархии категорий",
            )
        if current.id in seen:
            break
        seen.add(current.id)
        current = current.parent


def create_category(db: Session, data: CategoryCreate) -> Category:
    payload = data.model_dump()
    _ensure_valid_parent(db, None, payload.get("parent_id"))
    try:
        return category_repo.create(db, payload)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не удалось создать категорию",
        )


def update_category(
    db: Session, category_id: int, data: CategoryCreate | CategoryUpdate, *, partial: bool
) -> Category:
    category = get_category_or_404(db, category_id)
    changes = data.model_dump(exclude_unset=True) if partial else data.model_dump()
    _ensure_valid_parent(db, category_id, changes.get("parent_id"))
    try:
        return category_repo.update(db, category, changes)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не удалось обновить категорию",
        )


def delete_category(db: Session, category_id: int) -> None:
    category = get_category_or_404(db, category_id)
    try:
        category_repo.delete(db, category)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя удалить категорию: есть связанные товары",
        )
