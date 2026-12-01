from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ReviewBase(BaseModel):
    product_id: int = Field(gt=0)
    user_id: int = Field(gt=0)
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None


class ReviewCreate(ReviewBase):
    """Данные для создания отзыва."""

    pass


class ReviewUpdate(BaseModel):
    """Данные для частичного обновления отзыва."""

    rating: Optional[int] = Field(default=None, ge=1, le=5)
    comment: Optional[str] = None


class ReviewResponse(ReviewBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
