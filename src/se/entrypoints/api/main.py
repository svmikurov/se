from fastapi import FastAPI

from .di import factories
from .di.container import ApiContainer
from .routers import index, login, users

container = ApiContainer()
container.wire(
    modules=[
        factories,
    ]
)

app = FastAPI()

# app.container = container  # type: ignore[attr-defined]

app.include_router(index.router)
app.include_router(login.router)
app.include_router(users.router)
