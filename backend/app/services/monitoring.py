"""Monitoring Service - orchestrates pipeline monitoring."""
import random
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.models import Pipeline
from app.services.data_generator import generate_pipeline_run
from app.core.logging_config import logger


def run_monitoring_cycle(db: Session):
    """Execute one monitoring cycle for all pipelines."""
    pipelines = db.query(Pipeline).all()
    if not pipelines:
        logger.warning("No pipelines found for monitoring")
        return
    
    # Pick a random subset to "run" this cycle
    active = random.sample(pipelines, min(len(pipelines), random.randint(2, 5)))
    
    for pipeline in active:
        inject_anomaly = random.random() < 0.15
        generate_pipeline_run(db, pipeline, inject_anomaly=inject_anomaly)
    
    logger.info(f"Monitoring cycle complete: {len(active)} pipelines processed")
