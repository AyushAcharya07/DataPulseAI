import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from datapulse.api.routes.auth import router as auth_router
from datapulse.api.routes.pipelines import router as pipelines_router

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]

app = FastAPI(
    title="DataPulse AI",
    description=("A platform to register, execute, and monitor data pipelines."),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-CSRF-Token",
        "X-Workspace-ID",
    ],
)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "application": "DataPulse AI",
    }


app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"],
)

app.include_router(
    pipelines_router,
    prefix="/api/v1/pipelines",
    tags=["Pipelines"],
)
