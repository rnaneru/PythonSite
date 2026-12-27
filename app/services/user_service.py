"""Сервис пользователей: управление (admin) и профиль (ПЗ 13)."""

from typing import Optional

from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models.role import Role
from app.models.user import User
from app.repositories.user_repository import user_repo
from app.schemas.user import UserCreate, UserUpdate

ALLOWED_SORT_FIELDS = {"id", "name", "email", "created_at"}


def get_user_or_404(db: Session, user_id: int) -> User:
    user = user_repo.get(db, user_id)
    if user is None:
        raise NotFoundError("User", user_id)
    return user


def list_users(
    db: Session,
    *,
    page: int,
    per_page: int,
    sort_by: str,
    sort_order: str,
    search: Optional[str] = None,
) -> dict:
    query = user_repo.build_query(db)
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(User.name.ilike(pattern), User.email.ilike(pattern)))
    return user_repo.paginate_query(
        query,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
        allowed_sort_fields=ALLOWED_SORT_FIELDS,
    )


def _ensure_email_free(db: Session, email: str, exclude_id: int | None = None) -> None:
    query = db.query(User).filter(User.email == email)
    if exclude_id is not None:
        query = query.filter(User.id != exclude_id)
    if query.first() is not None:
        raise ConflictError("Email already registered", field="email")


def create_user(db: Session, data: UserCreate) -> User:
    if db.get(Role, data.role_id) is None:
        raise NotFoundError("Role", data.role_id)
    _ensure_email_free(db, data.email)
    payload = data.model_dump()
    payload["password_hash"] = hash_password(payload.pop("password"))
    try:
        return user_repo.create(db, payload)
    except IntegrityError:
        raise BadRequestError("Не удалось создать пользователя")


def update_user(db: Session, user_id: int, data: UserUpdate, *, is_admin: bool) -> User:
    user = get_user_or_404(db, user_id)
    changes = data.model_dump(exclude_unset=True)
    if "role_id" in changes:
        if not is_admin:
            raise ForbiddenError("Only admin can change roles")
        if db.get(Role, changes["role_id"]) is None:
            raise NotFoundError("Role", changes["role_id"])
    if "email" in changes:
        _ensure_email_free(db, changes["email"], exclude_id=user_id)
    if "password" in changes:
        changes["password_hash"] = hash_password(changes.pop("password"))
    try:
        return user_repo.update(db, user, changes)
    except IntegrityError:
        raise BadRequestError("Не удалось обновить пользователя")


def delete_user(db: Session, user_id: int) -> None:
    user = get_user_or_404(db, user_id)
    try:
        user_repo.delete(db, user)
    except IntegrityError:
        raise BadRequestError("Не удалось удалить пользователя")
