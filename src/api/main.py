from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uvicorn

from src.api.routes import generation, brands, status
from src.utils.config import Config


app = FastAPI(
    title="FIBO Brand Agent Orchestrator API",
    description="Multi-agent system for brand-consistent image generation using Bria FIBO",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(generation.router, prefix="/api", tags=["Generation"])
app.include_router(brands.router, prefix="/api", tags=["Brand DNA"])
app.include_router(status.router, prefix="/api", tags=["Status"])


Config.validate()
Config.OUTPUT_DIR.mkdir(exist_ok=True)
Config.IMAGES_DIR.mkdir(exist_ok=True)
Config.PARAMS_DIR.mkdir(exist_ok=True)
(Config.OUTPUT_DIR / "brand_profiles").mkdir(exist_ok=True)


app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")


@app.get("/")
async def root():
    return {
        "name": "FIBO Brand Agent Orchestrator",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/api/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
