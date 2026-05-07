"""Metrics, Anomalies, Alerts, Insights, and Dashboard API endpoints."""
from typing import List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, case
from app.models.database import get_db
from app.models.models import (Pipeline, PipelineRun, DataQualityMetric, 
                                 Anomaly, Alert, AIInsight, PipelineEvent)
from app.models.schemas import (DataQualityResponse, AnomalyResponse, 
                                  AlertResponse, AIInsightResponse, DashboardSummary, PredictionResponse)
from app.ml.predictor import predictor
from app.services.data_generator import generate_pipeline_run
import random

metrics_router = APIRouter(prefix="/api/metrics", tags=["Metrics"])
anomalies_router = APIRouter(prefix="/api/anomalies", tags=["Anomalies"])
alerts_router = APIRouter(prefix="/api/alerts", tags=["Alerts"])
insights_router = APIRouter(prefix="/api/insights", tags=["AI Insights"])
dashboard_router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])
predictions_router = APIRouter(prefix="/api/predictions", tags=["Predictions"])
simulate_router = APIRouter(prefix="/api/simulate", tags=["Simulation"])


# ==================== METRICS ====================

@metrics_router.get("/quality", response_model=List[DataQualityResponse])
def get_quality_metrics(pipeline_id: int = None, limit: int = 100, db: Session = Depends(get_db)):
    """Get data quality metrics."""
    query = db.query(DataQualityMetric)
    if pipeline_id:
        query = query.filter(DataQualityMetric.pipeline_id == pipeline_id)
    return query.order_by(desc(DataQualityMetric.measured_at)).limit(limit).all()


@metrics_router.get("/health")
def get_health_overview(db: Session = Depends(get_db)):
    """Get pipeline health overview."""
    pipelines = db.query(Pipeline).all()
    health = []
    for p in pipelines:
        latest_metric = db.query(DataQualityMetric).filter(
            DataQualityMetric.pipeline_id == p.id
        ).order_by(desc(DataQualityMetric.measured_at)).first()
        
        latest_run = db.query(PipelineRun).filter(
            PipelineRun.pipeline_id == p.id
        ).order_by(desc(PipelineRun.start_time)).first()
        
        health.append({
            "pipeline_id": p.id,
            "pipeline_name": p.name,
            "status": p.status,
            "quality_score": latest_metric.overall_score if latest_metric else 1.0,
            "last_run_status": latest_run.status if latest_run else "unknown",
            "last_run_time": latest_run.end_time.isoformat() if latest_run and latest_run.end_time else None,
            "latency_ms": latest_run.latency_ms if latest_run else 0,
            "records_processed": latest_run.records_processed if latest_run else 0
        })
    return health


# ==================== ANOMALIES ====================

@anomalies_router.get("", response_model=List[AnomalyResponse])
def list_anomalies(resolved: bool = None, pipeline_id: int = None, limit: int = 50, db: Session = Depends(get_db)):
    """List detected anomalies."""
    query = db.query(Anomaly)
    if resolved is not None:
        query = query.filter(Anomaly.is_resolved == resolved)
    if pipeline_id:
        query = query.filter(Anomaly.pipeline_id == pipeline_id)
    
    anomalies = query.order_by(desc(Anomaly.detected_at)).limit(limit).all()
    
    results = []
    for a in anomalies:
        pipeline = db.query(Pipeline).filter(Pipeline.id == a.pipeline_id).first()
        data = AnomalyResponse.model_validate(a).model_dump()
        data["pipeline_name"] = pipeline.name if pipeline else "Unknown"
        results.append(data)
    return results


@anomalies_router.get("/heatmap")
def get_anomaly_heatmap(db: Session = Depends(get_db)):
    """Get anomaly heatmap data (pipeline x hour)."""
    pipelines = db.query(Pipeline).all()
    now = datetime.utcnow()
    heatmap = []
    
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    for p in pipelines:
        for hour in range(24):
            for day_idx, day in enumerate(days):
                count = db.query(Anomaly).filter(
                    Anomaly.pipeline_id == p.id
                ).count()
                # Simulate hourly distribution
                simulated_count = max(0, int(count * random.uniform(0, 0.15)))
                if simulated_count > 0 or random.random() < 0.3:
                    heatmap.append({
                        "pipeline_name": p.name[:20],
                        "hour": hour,
                        "day": day,
                        "anomaly_count": simulated_count,
                        "severity": "critical" if simulated_count > 3 else ("warning" if simulated_count > 1 else "info")
                    })
    return heatmap[:200]  # Limit response size


# ==================== ALERTS ====================

@alerts_router.get("", response_model=List[AlertResponse])
def list_alerts(acknowledged: bool = None, limit: int = 50, db: Session = Depends(get_db)):
    """List alerts."""
    query = db.query(Alert)
    if acknowledged is not None:
        query = query.filter(Alert.is_acknowledged == acknowledged)
    
    alerts = query.order_by(desc(Alert.created_at)).limit(limit).all()
    
    results = []
    for a in alerts:
        pipeline = db.query(Pipeline).filter(Pipeline.id == a.pipeline_id).first()
        data = AlertResponse.model_validate(a).model_dump()
        data["pipeline_name"] = pipeline.name if pipeline else "Unknown"
        results.append(data)
    return results


@alerts_router.post("/{alert_id}/acknowledge")
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db)):
    """Acknowledge an alert."""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.is_acknowledged = True
    alert.acknowledged_by = "admin"
    alert.acknowledged_at = datetime.utcnow()
    db.commit()
    return {"status": "acknowledged", "alert_id": alert_id}


# ==================== AI INSIGHTS ====================

@insights_router.get("", response_model=List[AIInsightResponse])
def list_insights(insight_type: str = None, limit: int = 20, db: Session = Depends(get_db)):
    """List AI-generated insights."""
    query = db.query(AIInsight)
    if insight_type:
        query = query.filter(AIInsight.insight_type == insight_type)
    return query.order_by(desc(AIInsight.generated_at)).limit(limit).all()


# ==================== DASHBOARD ====================

@dashboard_router.get("/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):
    """Get dashboard summary with all key metrics."""
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Pipeline counts
    total_pipelines = db.query(Pipeline).count()
    healthy = db.query(Pipeline).filter(Pipeline.status == "healthy").count()
    warning = db.query(Pipeline).filter(Pipeline.status == "warning").count()
    critical = db.query(Pipeline).filter(Pipeline.status == "critical").count()
    
    # Today's runs
    today_runs = db.query(PipelineRun).filter(PipelineRun.start_time >= today_start).count()
    success_runs = db.query(PipelineRun).filter(
        PipelineRun.start_time >= today_start, PipelineRun.status == "success"
    ).count()
    success_rate = (success_runs / max(today_runs, 1)) * 100
    
    # Quality score
    avg_quality = db.query(func.avg(DataQualityMetric.overall_score)).scalar() or 0
    
    # Anomalies
    total_anomalies = db.query(Anomaly).count()
    unresolved = db.query(Anomaly).filter(Anomaly.is_resolved == False).count()
    
    # Active alerts
    active_alerts = db.query(Alert).filter(Alert.is_acknowledged == False).count()
    
    # Recent events
    events = db.query(PipelineEvent).order_by(desc(PipelineEvent.created_at)).limit(20).all()
    recent_events = [{
        "id": e.id,
        "pipeline_id": e.pipeline_id,
        "event_type": e.event_type,
        "message": e.message,
        "severity": e.severity,
        "created_at": e.created_at.isoformat()
    } for e in events]
    
    # Quality trend (last 48 hours, aggregated by hour)
    quality_data = db.query(DataQualityMetric).filter(
        DataQualityMetric.measured_at >= now - timedelta(hours=48)
    ).order_by(DataQualityMetric.measured_at).all()
    
    quality_trend = []
    if quality_data:
        # Group by hour
        hourly = {}
        for m in quality_data:
            hour_key = m.measured_at.strftime("%Y-%m-%d %H:00")
            if hour_key not in hourly:
                hourly[hour_key] = []
            hourly[hour_key].append(m.overall_score)
        
        for hour_key in sorted(hourly.keys()):
            scores = hourly[hour_key]
            quality_trend.append({
                "timestamp": hour_key,
                "avg_score": round(sum(scores) / len(scores) * 100, 1),
                "min_score": round(min(scores) * 100, 1),
                "max_score": round(max(scores) * 100, 1),
                "count": len(scores)
            })
    
    # Pipeline health list
    pipelines = db.query(Pipeline).all()
    pipeline_health = []
    for p in pipelines:
        latest = db.query(DataQualityMetric).filter(
            DataQualityMetric.pipeline_id == p.id
        ).order_by(desc(DataQualityMetric.measured_at)).first()
        
        pipeline_health.append({
            "id": p.id,
            "name": p.name,
            "status": p.status,
            "quality_score": round((latest.overall_score if latest else 1.0) * 100, 1),
            "source_type": p.source_type
        })
    
    # Anomaly distribution
    anomaly_types = db.query(
        Anomaly.anomaly_type, func.count(Anomaly.id)
    ).group_by(Anomaly.anomaly_type).all()
    
    anomaly_distribution = [{"type": t, "count": c} for t, c in anomaly_types]
    
    return {
        "total_pipelines": total_pipelines,
        "healthy_pipelines": healthy,
        "warning_pipelines": warning,
        "critical_pipelines": critical,
        "total_runs_today": today_runs,
        "success_rate": round(success_rate, 1),
        "avg_quality_score": round(avg_quality * 100, 1),
        "total_anomalies": total_anomalies,
        "unresolved_anomalies": unresolved,
        "active_alerts": active_alerts,
        "recent_events": recent_events,
        "quality_trend": quality_trend,
        "pipeline_health": pipeline_health,
        "anomaly_distribution": anomaly_distribution
    }


# ==================== PREDICTIONS ====================

@predictions_router.get("")
def get_predictions(db: Session = Depends(get_db)):
    """Get failure predictions for all pipelines."""
    pipelines = db.query(Pipeline).all()
    predictions = []
    
    for p in pipelines:
        recent_metrics = db.query(DataQualityMetric).filter(
            DataQualityMetric.pipeline_id == p.id
        ).order_by(desc(DataQualityMetric.measured_at)).limit(20).all()
        
        metrics_list = [{
            "latency_ms": db.query(PipelineRun).filter(PipelineRun.id == m.run_id).first().latency_ms if db.query(PipelineRun).filter(PipelineRun.id == m.run_id).first() else 100,
            "overall_score": m.overall_score,
            "null_percentage": m.null_percentage,
            "duplicate_percentage": m.duplicate_percentage
        } for m in recent_metrics]
        
        prediction = predictor.predict_failure(p.id, p.name, metrics_list)
        predictions.append(prediction)
    
    # Sort by failure probability descending
    predictions.sort(key=lambda x: x["failure_probability"], reverse=True)
    return predictions


# ==================== SIMULATION ====================

@simulate_router.post("/ingest")
def trigger_ingestion(db: Session = Depends(get_db)):
    """Trigger a simulated data ingestion cycle."""
    pipelines = db.query(Pipeline).all()
    if not pipelines:
        return {"status": "error", "message": "No pipelines found"}
    
    pipeline = random.choice(pipelines)
    run = generate_pipeline_run(db, pipeline, inject_anomaly=random.random() < 0.3)
    
    return {
        "status": "success",
        "pipeline": pipeline.name,
        "run_id": run.id,
        "run_status": run.status,
        "records_processed": run.records_processed
    }
