"""Зависимости аутентификации и RBAC (ПЗ 13)."""

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session, joinedload

from app.core.security import decode_token
from app.database import get_db
from app.exceptions import ForbiddenError, UnauthorizedError
from app.models.user import User

# auto_error=False: отсутствующий токен обрабатываем сами — единый формат ошибок.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)

ROLE_USER = "user"
ROLE_MANAGER = "manager"
ROLE_ADMIN = "admin"
ROLE_HIERARCHY = {ROLE_USER: 0, ROLE_MANAGER: 1, ROLE_ADMIN: 2}


def role_level(user: User) -> int:
    return ROLE_HIERARCHY.get(user.role.name, 0)


def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Извлекает текущего пользователя из JWT (Authorization: Bearer ...)."""
    if token is None:
        raise UnauthorizedError()
    payload = decode_token(token)
    if payload is None:
        raise UnauthorizedError()
    email = payload.get("sub")
    if not email:
        raise UnauthorizedError()
    # Роль грузим сразу (JOIN): иначе +1 запрос на каждый защищённый эндпоинт.
    user = db.query(User).options(joinedload(User.role)).filter(User.email == email).first()
    if user is None:
        raise UnauthorizedError()
    if not user.is_active:
        raise ForbiddenError("Account is disabled")
    return user


def require_role(required_role: str):
    """Зависимость: роль не ниже требуемой (admin > manager > user)."""

    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if role_level(current_user) < ROLE_HIERARCHY[required_role]:
            raise ForbiddenError(f"Requires {required_role} role or higher")
        return current_user

    return role_checker