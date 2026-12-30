"""ASGI entry point for the internal AI service."""

from fastapi import FastAPI

from app.core.config import Settings

settings = Settings()
app = FastAPI(title=settings.app_name, version="0.1.0", debug=settings.debug)
