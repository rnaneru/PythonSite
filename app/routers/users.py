"""Эндпоинты пользователей.

CRUD будет реализован на следующем практическом занятии.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["users"])
