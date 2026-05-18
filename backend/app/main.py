from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from .routes import allocation, resources, emergencies

app = FastAPI(
    title="Dome Rescue Dispatch Engine",
    description="Helicopter dispatch optimization for search-and-rescue operations",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(allocation.router, prefix="/api/allocation", tags=["allocation"])
app.include_router(resources.router, prefix="/api/resources", tags=["resources"])
app.include_router(emergencies.router, prefix="/api/emergencies", tags=["emergencies"])


@app.get("/")
async def root():
    """API health check."""
    return {
        "status": "operational",
        "service": "Dome Rescue Dispatch Engine",
        "version": "1.0.0"
    }


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}
