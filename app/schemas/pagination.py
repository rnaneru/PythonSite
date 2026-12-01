from typing import Generic, List, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class PaginationMeta(BaseModel):
    total: int = Field(ge=0, description="Всего записей")
    page: int = Field(ge=1, description="Текущая страница")
    per_page: int = Field(ge=1, description="Записей на странице")
    total_pages: int = Field(ge=0, description="Всего страниц")


class PaginatedResponse(BaseModel, Generic[T]):
    """Единый формат ответа для списков с пагинацией."""

    model_config = ConfigDict(from_attributes=True)

    items: List[T]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    per_page: int = Field(ge=1)
    total_pages: int = Field(ge=0)
