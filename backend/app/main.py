"""FastAPI main application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.api import hcps, interactions, materials, chat

settings = get_settings()

app = FastAPI(
    title="HCP CRM - AI-First CRM for Life Sciences",
    description="AI-powered CRM system for managing Healthcare Professional interactions with LangGraph agent",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(hcps.router)
app.include_router(interactions.router)
app.include_router(materials.router)
app.include_router(chat.router)


@app.get("/")
async def root():
    return {
        "app": "HCP CRM - AI-First CRM",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
