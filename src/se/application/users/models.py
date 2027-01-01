from pydantic import BaseModel, Field


class UserBase(BaseModel):
    id: int
    username: str = Field(min_length=3, max_length=255)
    is_active: bool = True


class UserInDB(UserBase):
    hashed_password: str


class UserCreate(BaseModel):
    username: str
    password: str
