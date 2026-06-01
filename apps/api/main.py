from fastapi import FastAPI

from presentation.exception_handlers import EXCEPTION_HANDLERS
from presentation.routers.auth import router as auth_router

app = FastAPI(title="AI Ticketing API", version="0.1.0")

for exc_class, handler in EXCEPTION_HANDLERS.items():
    app.add_exception_handler(exc_class, handler)

app.include_router(auth_router)
