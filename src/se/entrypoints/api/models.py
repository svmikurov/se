from pydantic import BaseModel, Field


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class TokenPayload(BaseModel):
    sub: str = Field(min_length=1)
