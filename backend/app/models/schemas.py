"""Pydantic schemas for API request/response validation."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, EmailStr, Field


# ==================== AUTH ====================

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., min_length=6)
    full_name: str = ""


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ==================== PIPELINE ====================

class PipelineCreate(BaseModel):
    name: str
    description: str = ""
    source_type: str = "kafka"
    destination_type: str = "warehouse"
    schema_definition: Optional[Dict[str, Any]] = None
    owner: str = "system"
    schedule: str = "*/5 * * * *"


class PipelineResponse(BaseModel):
    id: int
    name: str
    description: str
    source_type: str
    destination_type: str
    status: str
    owner: str
    schedule: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PipelineDetailResponse(PipelineResponse):
    recent_runs: List[Dict[str, Any]] = []
    quality_trend: List[Dict[str, Any]] = []
    anomaly_count: int = 0
    alert_count: int = 0


# ==================== PIPELINE RUN ====================

class PipelineRunResponse(BaseModel):
    id: int
    pipeline_id: int
    status: str
    records_processed: int
    records_failed: int
    records_skipped: int
    start_time: datetime
    end_time: Optional[datetime]
    duration_seconds: float
    latency_ms: float
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


# ==================== DATA QUALITY ====================

class DataQualityResponse(BaseModel):
    id: int
    run_id: int
    pipeline_id: int
    completeness_score: float
    accuracy_score: float
    consistency_score: float
    timeliness_score: float
    validity_score: float
    overall_score: float
    null_percentage: float
    duplicate_percentage: float
    invalid_records: int
    schema_violations: int
    outlier_count: int
    measured_at: datetime
    
    class Config:
        from_attributes = True


# ==================== ANOMALY ====================

class AnomalyResponse(BaseModel):
    id: int
    pipeline_id: int
    anomaly_type: str
    severity: str
    description: str
    metric_name: str
    expected_value: Optional[float]
    actual_value: Optional[float]
    deviation_score: float
    is_resolved: bool
    detected_at: datetime
    resolved_at: Optional[datetime]
    model_used: str
    pipeline_name: str = ""
    
    class Config:
        from_attributes = True


# ==================== ALERT ====================

class AlertResponse(BaseModel):
    id: int
    pipeline_id: int
    title: str
    message: str
    severity: str
    category: str
    is_acknowledged: bool
    acknowledged_by: Optional[str]
    acknowledged_at: Optional[datetime]
    created_at: datetime
    pipeline_name: str = ""
    
    class Config:
        from_attributes = True


# ==================== AI INSIGHT ====================

class AIInsightResponse(BaseModel):
    id: int
    pipeline_id: Optional[int]
    anomaly_id: Optional[int]
    insight_type: str
    title: str
    content: str
    confidence_score: float
    recommendations: Optional[List[str]]
    generated_at: datetime
    model_used: str
    
    class Config:
        from_attributes = True


# ==================== DASHBOARD ====================

class DashboardSummary(BaseModel):
    total_pipelines: int = 0
    healthy_pipelines: int = 0
    warning_pipelines: int = 0
    critical_pipelines: int = 0
    total_runs_today: int = 0
    success_rate: float = 0.0
    avg_quality_score: float = 0.0
    total_anomalies: int = 0
    unresolved_anomalies: int = 0
    active_alerts: int = 0
    recent_events: List[Dict[str, Any]] = []
    quality_trend: List[Dict[str, Any]] = []
    pipeline_health: List[Dict[str, Any]] = []
    anomaly_distribution: List[Dict[str, Any]] = []


class HeatmapData(BaseModel):
    pipeline_name: str
    hour: int
    day: str
    anomaly_count: int
    severity: str


class PredictionResponse(BaseModel):
    pipeline_id: int
    pipeline_name: str
    failure_probability: float
    predicted_issues: List[str]
    risk_level: str
    next_predicted_failure: Optional[str]
    contributing_factors: List[Dict[str, Any]]
