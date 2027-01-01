from fastapi import FastAPI

from .deps import security
from .di import factories
from .di.container import MainContainer
from .routers import index, login, users

container = MainContainer()
container.wire(
    modules=[
        login,
        security,
        factories,
    ]
)

app = FastAPI()

# app.container = container  # type: ignore[attr-defined]

app.include_router(index.router)
app.include_router(login.router)
app.include_router(users.router)
