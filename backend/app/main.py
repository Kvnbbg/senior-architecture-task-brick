"""Application entry point – minimal FastAPI setup for the isolated brick."""
from fastapi import FastAPI

from app.mission import mission_router
from app.router import router

app = FastAPI(
    title="Senior Task Brick",
    description="Strictly typed, isolated Task management service demonstrating senior architecture.",
    version="1.0.0",
)

app.include_router(router)
app.include_router(mission_router)
