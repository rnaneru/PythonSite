"""Репозиторий пользователей нужен только для проверки существования user_id."""

from app.models.user import User
from app.repositories.base import CRUDRepository


class UserRepository(CRUDRepository[User]):
    def __init__(self):
        super().__init__(User)


user_repo = UserRepository()
