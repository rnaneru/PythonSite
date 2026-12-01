from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import BadRequestError, NotFoundError
from app.models.category import Category
from app.repositories.category_repository import category_repo
from app.schemas.category import CategoryCreate, CategoryUpdate

ALLOWED_SORT_FIELDS = {"id", "name", "parent_id"}


def get_category_or_404(db: Session, category_id: int) -> Category:
    category = category_repo.get(db, category_id)
    if category is None:
        raise NotFoundError("Category", category_id)
    return category


def list_categories(
    db: Session,
    *,
    page: int,
    per_page: int,
    sort_by: str,
    sort_order: str,
    parent_id: int | None = None,
    root_only: bool | None = None,
    has_products: bool | None = None,
    search: str | None = None,
) -> dict:
    if parent_id is not None:
        get_category_or_404(db, parent_id)

    return category_repo.list_filtered(
        db,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
        allowed_sort_fields=ALLOWED_SORT_FIELDS,
        parent_id=parent_id,
        root_only=root_only,
        has_products=has_products,
        search=search,
    )


def _ensure_valid_parent(
    db: Session, category_id: int | None, parent_id: int | None
) -> None:
    """Проверяем родителя и защищаем иерархию от циклов."""
    if parent_id is None:
        return

    if category_id is not None and parent_id == category_id:
        raise BadRequestError(
            message="Категория не может быть своим родителем",
            field="parent_id",
            error_code="VALIDATION_ERROR",
        )

    parent = category_repo.get(db, parent_id)
    if parent is None:
        raise NotFoundError("Category", parent_id)

    seen: set[int] = set()
    current = parent
    while current is not None:
        if category_id is not None and current.id == category_id:
            raise BadRequestError(
                message="Обнаружен цикл в иерархии категорий",
                field="parent_id",
                error_code="VALIDATION_ERROR",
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
        raise BadRequestError("Не удалось создать категорию")


def update_category(
    db: Session, category_id: int, data: CategoryCreate | CategoryUpdate, *, partial: bool
) -> Category:
    category = get_category_or_404(db, category_id)
    changes = data.model_dump(exclude_unset=True) if partial else data.model_dump()
    _ensure_valid_parent(db, category_id, changes.get("parent_id"))
    try:
        return category_repo.update(db, category, changes)
    except IntegrityError:
        raise BadRequestError("Не удалось обновить категорию")


def delete_category(db: Session, category_id: int) -> None:
    category = get_category_or_404(db, category_id)
    try:
        category_repo.delete(db, category)
    except IntegrityError:
        raise BadRequestError("Нельзя удалить категорию: есть связанные товары")
