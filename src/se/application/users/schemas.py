from pydantic import BaseModel, Field


class AuthData(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6)
    question_timeout: float = Field(default=15.0, ge=3.0, le=60.0)
