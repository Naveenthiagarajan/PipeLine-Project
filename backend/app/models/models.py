"""SQLAlchemy ORM models for the Data Quality Platform."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from app.models.database import Base
import enum


class PipelineStatus(str, enum.Enum):
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    STOPPED = "stopped"


class AlertSeverity(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    FATAL = "fatal"


class AnomalyType(str, enum.Enum):
    SPIKE = "spike"
    DROP = "drop"
    DRIFT = "drift"
    SCHEMA_CHANGE = "schema_change"
    LATENCY = "latency"
    MISSING_DATA = "missing_data"
    DUPLICATE = "duplicate"


class User(Base):
    """User model for authentication."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), default="")
    role = Column(String(50), default="viewer")  # admin, editor, viewer
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)


class Pipeline(Base):
    """Data pipeline definition."""
    __tablename__ = "pipelines"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    source_type = Column(String(100), default="kafka")  # kafka, api, database, file
    destination_type = Column(String(100), default="warehouse")
    schema_definition = Column(JSON, nullable=True)
    status = Column(String(50), default=PipelineStatus.HEALTHY)
    owner = Column(String(255), default="system")
    schedule = Column(String(100), default="*/5 * * * *")  # cron expression
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    runs = relationship("PipelineRun", back_populates="pipeline")
    anomalies = relationship("Anomaly", back_populates="pipeline")
    alerts = relationship("Alert", back_populates="pipeline")


class PipelineRun(Base):
    """Individual pipeline execution record."""
    __tablename__ = "pipeline_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=False)
    status = Column(String(50), default="running")  # running, success, failed, warning
    records_processed = Column(Integer, default=0)
    records_failed = Column(Integer, default=0)
    records_skipped = Column(Integer, default=0)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, default=0)
    latency_ms = Column(Float, default=0)
    error_message = Column(Text, nullable=True)
    metadata_json = Column(JSON, nullable=True)
    
    pipeline = relationship("Pipeline", back_populates="runs")
    quality_metrics = relationship("DataQualityMetric", back_populates="run")


class DataQualityMetric(Base):
    """Data quality metrics for each pipeline run."""
    __tablename__ = "data_quality_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("pipeline_runs.id"), nullable=False)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=False)
    completeness_score = Column(Float, default=1.0)  # 0-1
    accuracy_score = Column(Float, default=1.0)
    consistency_score = Column(Float, default=1.0)
    timeliness_score = Column(Float, default=1.0)
    validity_score = Column(Float, default=1.0)
    overall_score = Column(Float, default=1.0)
    null_percentage = Column(Float, default=0.0)
    duplicate_percentage = Column(Float, default=0.0)
    invalid_records = Column(Integer, default=0)
    schema_violations = Column(Integer, default=0)
    outlier_count = Column(Integer, default=0)
    measured_at = Column(DateTime, default=datetime.utcnow)
    details = Column(JSON, nullable=True)
    
    run = relationship("PipelineRun", back_populates="quality_metrics")


class Anomaly(Base):
    """Detected anomalies in pipeline data."""
    __tablename__ = "anomalies"
    
    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=False)
    anomaly_type = Column(String(50), default=AnomalyType.SPIKE)
    severity = Column(String(50), default=AlertSeverity.WARNING)
    description = Column(Text, default="")
    metric_name = Column(String(255), default="")
    expected_value = Column(Float, nullable=True)
    actual_value = Column(Float, nullable=True)
    deviation_score = Column(Float, default=0.0)
    is_resolved = Column(Boolean, default=False)
    detected_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    model_used = Column(String(100), default="isolation_forest")
    details = Column(JSON, nullable=True)
    
    pipeline = relationship("Pipeline", back_populates="anomalies")


class Alert(Base):
    """System alerts for pipeline issues."""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=False)
    title = Column(String(500), nullable=False)
    message = Column(Text, default="")
    severity = Column(String(50), default=AlertSeverity.WARNING)
    category = Column(String(100), default="quality")  # quality, performance, failure, schema
    is_acknowledged = Column(Boolean, default=False)
    acknowledged_by = Column(String(255), nullable=True)
    acknowledged_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    details = Column(JSON, nullable=True)
    
    pipeline = relationship("Pipeline", back_populates="alerts")


class AIInsight(Base):
    """AI-generated insights and explanations."""
    __tablename__ = "ai_insights"
    
    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=True)
    anomaly_id = Column(Integer, ForeignKey("anomalies.id"), nullable=True)
    insight_type = Column(String(100), default="root_cause")  # root_cause, summary, recommendation, prediction
    title = Column(String(500), default="")
    content = Column(Text, default="")
    confidence_score = Column(Float, default=0.8)
    recommendations = Column(JSON, nullable=True)
    generated_at = Column(DateTime, default=datetime.utcnow)
    model_used = Column(String(100), default="gpt-3.5-turbo")


class PipelineEvent(Base):
    """Event log for pipeline activities."""
    __tablename__ = "pipeline_events"
    
    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=True)
    event_type = Column(String(100), nullable=False)  # run_start, run_end, anomaly_detected, alert_created, schema_change
    message = Column(Text, default="")
    severity = Column(String(50), default="info")
    metadata_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
