from fastapi import FastAPI

from se.entrypoints.di import Container

from .di import factories
from .routers import index, login, users

container = Container()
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
