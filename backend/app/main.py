from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

from app.core.config import settings
from app.core.database import create_tables
from app.routes import auth, projects, plans
from app.routes import subscriptions
from app.routes import features

app = FastAPI(
    title="OpenBuild AI API",
    description="AI-powered building plan generation platform",
    version="1.0.0",
    debug=settings.DEBUG
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(plans.router)
app.include_router(subscriptions.router)
app.include_router(features.router)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "OpenBuild AI API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.on_event("startup")
def startup_event():
    """Create database tables on startup"""
    create_tables()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
