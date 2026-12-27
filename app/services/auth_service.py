"""Регистрация, логин и профиль текущего пользователя (ПЗ 13)."""

from sqlalchemy.orm import Session

from app.core.dependencies import ROLE_USER
from app.core.security import create_access_token, hash_password, verify_password
from app.exceptions import ConflictError, ForbiddenError, UnauthorizedError
from app.models.role import Role
from app.models.user import User
from app.schemas.auth import UserLogin, UserRegister


def _user_response(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "role": user.role.name,
        "is_active": bool(user.is_active),
        "created_at": user.created_at,
    }


def _default_role(db: Session) -> Role:
    role = db.query(Role).filter(Role.name == ROLE_USER).first()
    if role is None:
        role = Role(name=ROLE_USER)
        db.add(role)
        db.flush()
    return role


def register(db: Session, data: UserRegister) -> dict:
    existing = db.query(User).filter(User.email == data.email).first()
    if existing is not None:
        raise ConflictError("Email already registered", field="email")

    user = User(
        email=data.email,
        name=data.name,
        password_hash=hash_password(data.password),
        role_id=_default_role(db).id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _user_response(user)


def login(db: Session, data: UserLogin) -> dict:
    user = db.query(User).filter(User.email == data.email).first()
    # Одинаковое сообщение для обоих случаев — защита от перебора.
    if user is None or not verify_password(data.password, user.password_hash):
        raise UnauthorizedError("Incorrect email or password")
    if not user.is_active:
        raise ForbiddenError("Account is disabled")

    access_token = create_access_token({"sub": user.email, "role": user.role.name})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": _user_response(user),
    }


def me(user: User) -> dict:
    return _user_response(user)
