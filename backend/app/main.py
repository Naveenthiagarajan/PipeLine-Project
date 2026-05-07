"""Main FastAPI application - AI Data Quality & Pipeline Monitoring Platform."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import get_settings
from app.core.logging_config import logger
from app.models.database import init_db, SessionLocal
from app.api.auth import router as auth_router
from app.api.pipelines import router as pipelines_router
from app.api.dashboard import (
    metrics_router, anomalies_router, alerts_router,
    insights_router, dashboard_router, predictions_router, simulate_router
)
from app.services.data_generator import seed_pipelines, generate_historical_data, generate_ai_insights
from app.services.monitoring import run_monitoring_cycle

settings = get_settings()
scheduler = BackgroundScheduler()


def scheduled_monitoring():
    """Background task: run monitoring cycle."""
    db = SessionLocal()
    try:
        run_monitoring_cycle(db)
    except Exception as e:
        logger.error(f"Monitoring cycle error: {e}")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle."""
    logger.info("[START] Starting AI Data Quality & Pipeline Monitoring Platform")
    
    # Initialize database
    init_db()
    logger.info("[OK] Database initialized")
    
    # Seed data
    db = SessionLocal()
    try:
        seed_pipelines(db)
        generate_historical_data(db, hours=48)
        generate_ai_insights(db)
        logger.info("[OK] Sample data seeded")
    finally:
        db.close()
    
    # Start background monitoring scheduler
    scheduler.add_job(scheduled_monitoring, 'interval', seconds=settings.MONITORING_INTERVAL_SECONDS)
    scheduler.start()
    logger.info(f"[OK] Monitoring scheduler started (interval: {settings.MONITORING_INTERVAL_SECONDS}s)")
    
    yield
    
    # Shutdown
    scheduler.shutdown()
    logger.info("[SHUTDOWN] Application shutdown complete")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Enterprise-grade data quality monitoring and ML-powered anomaly detection platform",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router)
app.include_router(pipelines_router)
app.include_router(metrics_router)
app.include_router(anomalies_router)
app.include_router(alerts_router)
app.include_router(insights_router)
app.include_router(dashboard_router)
app.include_router(predictions_router)
app.include_router(simulate_router)


@app.get("/")
def root():
    """Health check endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "healthy",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Detailed health check."""
    return {"status": "healthy", "database": "connected", "scheduler": "running"}
