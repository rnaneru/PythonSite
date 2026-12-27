from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    phone: str | None = None


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)
    role_id: int = Field(gt=0)


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    phone: str | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)
    role_id: int | None = Field(default=None, gt=0)


class UserRead(UserBase):
    id: int
    role_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
