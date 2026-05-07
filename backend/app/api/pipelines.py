"""Pipeline management API endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.models.database import get_db
from app.models.models import Pipeline, PipelineRun, DataQualityMetric, Anomaly, Alert
from app.models.schemas import PipelineResponse, PipelineDetailResponse, PipelineRunResponse

router = APIRouter(prefix="/api/pipelines", tags=["Pipelines"])


@router.get("", response_model=List[PipelineResponse])
def list_pipelines(db: Session = Depends(get_db)):
    """List all pipelines."""
    pipelines = db.query(Pipeline).order_by(Pipeline.name).all()
    return pipelines


@router.get("/{pipeline_id}")
def get_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    """Get pipeline details with recent runs and quality trends."""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    recent_runs = db.query(PipelineRun).filter(
        PipelineRun.pipeline_id == pipeline_id
    ).order_by(desc(PipelineRun.start_time)).limit(20).all()
    
    quality_metrics = db.query(DataQualityMetric).filter(
        DataQualityMetric.pipeline_id == pipeline_id
    ).order_by(desc(DataQualityMetric.measured_at)).limit(50).all()
    
    anomaly_count = db.query(Anomaly).filter(Anomaly.pipeline_id == pipeline_id, Anomaly.is_resolved == False).count()
    alert_count = db.query(Alert).filter(Alert.pipeline_id == pipeline_id, Alert.is_acknowledged == False).count()
    
    return {
        **PipelineResponse.model_validate(pipeline).model_dump(),
        "recent_runs": [PipelineRunResponse.model_validate(r).model_dump() for r in recent_runs],
        "quality_trend": [{
            "timestamp": m.measured_at.isoformat(),
            "overall_score": m.overall_score,
            "completeness": m.completeness_score,
            "accuracy": m.accuracy_score,
            "consistency": m.consistency_score,
            "timeliness": m.timeliness_score,
            "null_percentage": m.null_percentage,
            "duplicate_percentage": m.duplicate_percentage
        } for m in quality_metrics],
        "anomaly_count": anomaly_count,
        "alert_count": alert_count
    }


@router.get("/{pipeline_id}/runs", response_model=List[PipelineRunResponse])
def get_pipeline_runs(pipeline_id: int, limit: int = 50, db: Session = Depends(get_db)):
    """Get pipeline run history."""
    runs = db.query(PipelineRun).filter(
        PipelineRun.pipeline_id == pipeline_id
    ).order_by(desc(PipelineRun.start_time)).limit(limit).all()
    return runs
