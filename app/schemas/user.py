from pydantic import BaseModel, ConfigDict


class UserBase(BaseModel):
    name: str
    email: str
    phone: str | None = None


class UserCreate(UserBase):
    password: str
    role_id: int


class UserRead(UserBase):
    id: int
    role_id: int

    model_config = ConfigDict(from_attributes=True)
