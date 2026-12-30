"""ASGI entry point for the internal AI service."""

from fastapi import FastAPI

app = FastAPI(title="AI Pulse AI Service", version="0.1.0")
