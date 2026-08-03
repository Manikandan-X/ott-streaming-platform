from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import api_router
from app.exceptions.handlers import register_exception_handlers
from app.core.config import settings
from app.core.scheduler import start_scheduler

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)

@app.on_event("startup")
def startup():

    start_scheduler()
    
app.mount(
    "/avatars",
    StaticFiles(directory="app/uploads/avatars"),
    name="avatars",
)

app.mount(
    "/thumbnails",
    StaticFiles(directory="app/uploads/thumbnails"),
    name="thumbnails",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React (Create React App)
        "http://127.0.0.1:3000",
        "http://localhost:5173",  # React (Vite)
        "http://127.0.0.1:5173",
        "http://localhost:5500", 
        "http://127.0.0.1:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(
    api_router,
    prefix="/api/v1",
)

@app.get("/")
def root():
    return {
        "message": "OTT Streaming Platform API"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }