from pydantic import BaseModel

from se.domain import Card


class PresentationSchema(BaseModel):
    presentation: Card
