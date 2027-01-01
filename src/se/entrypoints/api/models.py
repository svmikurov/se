from pydantic import BaseModel, Field

# Token


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class TokenPayload(BaseModel):
    sub: str = Field(min_length=1)


# User


class UserCreateRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class UserUpdateRequest(BaseModel):
    username: str = Field(min_length=1)


class UserPublic(BaseModel):
    username: str
