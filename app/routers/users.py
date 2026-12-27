"""Эндпоинты пользователей: управление — admin, профиль — свой или admin (ПЗ 13)."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import ROLE_ADMIN, get_current_user, require_role
from app.database import get_db
from app.exceptions import ForbiddenError
from app.models.user import User
from app.schemas.pagination import PaginatedResponse
from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.services import user_service

router = APIRouter(prefix="/users", tags=["users"])


def _check_self_or_admin(user_id: int, current_user: User) -> None:
    if current_user.id != user_id and current_user.role.name != ROLE_ADMIN:
        raise ForbiddenError("Not authorized to access this user")


@router.get("/", response_model=PaginatedResponse[UserRead])
def list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    sort_by: str = Query("id"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$"),
    search: str | None = Query(None, min_length=2, max_length=100),
    current_user: User = Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    """Список пользователей — только admin."""
    return user_service.list_users(
        db, page=page, per_page=per_page, sort_by=sort_by, sort_order=sort_order, search=search
    )


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    data: UserCreate,
    current_user: User = Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    """Создать пользователя с ролью — только admin."""
    return user_service.create_user(db, data)


@router.get("/{user_id}", response_model=UserRead)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Профиль: свой или admin."""
    _check_self_or_admin(user_id, current_user)
    return user_service.get_user_or_404(db, user_id)


@router.patch("/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Обновить профиль: свой или admin; смена роли — только admin."""
    _check_self_or_admin(user_id, current_user)
    return user_service.update_user(db, user_id, data, is_admin=current_user.role.name == ROLE_ADMIN)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    current_user: User = Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    """Удалить пользователя — только admin."""
    user_service.delete_user(db, user_id)
    return None
