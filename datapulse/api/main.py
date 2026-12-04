from fastapi import FastAPI

from datapulse.api.routes.pipelines import router as pipelines_router

app = FastAPI(
    title="DataPulse AI",
    description="A platform to register, execute, and monitor data pipelines.",
    version="1.0.0",
)


@app.get("/health", tags=["Health"])
def health_check():
    """Check whether the DataPulse API is running."""

    return {
        "status": "healthy",
        "application": "DataPulse AI",
    }


app.include_router(
    pipelines_router,
    prefix="/api/v1/pipelines",
    tags=["Pipelines"],
)
