from pydantic import BaseModel, Field


class CreateUserCmd(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)
