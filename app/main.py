from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.endpoints import router as v1_router





def create_app() -> FastAPI:

    
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version="1.0.0",
    )

    app.frontend(
        "/",
        directory="frontend"
    )

    origins = [
        "http://127.0.0.1:8000",
    ]


    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(v1_router)

    @app.get("/health", tags=["System Telemetry"])
    async def health_check() -> dict:
        return {"status": "healthy", "service": settings.PROJECT_NAME}

    return app

app = create_app()