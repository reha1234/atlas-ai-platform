from fastapi import FastAPI

from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
)


@app.get("/health", tags=["System"])
def health():
    return {
        "status": "healthy",
        "application": settings.app_name,
        "environment": settings.app_env,
    }