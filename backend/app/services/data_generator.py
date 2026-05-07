"""Data Generator - Simulates enterprise data pipeline streams."""
import random
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.models import Pipeline, PipelineRun, DataQualityMetric, Anomaly, Alert, AIInsight, PipelineEvent
from app.core.logging_config import logger


# Simulated pipeline configurations
PIPELINE_CONFIGS = [
    {
        "name": "Transaction Processing Pipeline",
        "description": "Processes real-time financial transactions from payment gateway",
        "source_type": "kafka",
        "destination_type": "warehouse",
        "owner": "Finance Team",
        "schedule": "*/1 * * * *"
    },
    {
        "name": "User Activity Stream",
        "description": "Tracks user behavior, clicks, sessions across web and mobile",
        "source_type": "kafka",
        "destination_type": "data_lake",
        "owner": "Product Analytics",
        "schedule": "*/2 * * * *"
    },
    {
        "name": "API Gateway Logs",
        "description": "Ingests and processes API gateway logs for monitoring",
        "source_type": "api",
        "destination_type": "elasticsearch",
        "owner": "Platform Engineering",
        "schedule": "*/5 * * * *"
    },
    {
        "name": "Delivery Tracking ETL",
        "description": "ETL pipeline for logistics and delivery tracking data",
        "source_type": "database",
        "destination_type": "warehouse",
        "owner": "Logistics Team",
        "schedule": "0 */1 * * *"
    },
    {
        "name": "Customer 360 Aggregation",
        "description": "Aggregates customer data from multiple sources for unified profile",
        "source_type": "database",
        "destination_type": "warehouse",
        "owner": "Data Engineering",
        "schedule": "0 */4 * * *"
    },
    {
        "name": "ML Feature Store Pipeline",
        "description": "Computes and stores ML features for recommendation engine",
        "source_type": "kafka",
        "destination_type": "feature_store",
        "owner": "ML Engineering",
        "schedule": "*/10 * * * *"
    },
    {
        "name": "Inventory Sync Pipeline",
        "description": "Synchronizes inventory data across warehouses and e-commerce",
        "source_type": "api",
        "destination_type": "database",
        "owner": "Supply Chain",
        "schedule": "*/15 * * * *"
    },
    {
        "name": "Clickstream Analytics",
        "description": "Processes clickstream data for real-time analytics dashboards",
        "source_type": "kafka",
        "destination_type": "data_lake",
        "owner": "Marketing Analytics",
        "schedule": "*/3 * * * *"
    }
]


ANOMALY_DESCRIPTIONS = {
    "spike": [
        "Unusual spike in record volume detected - {value:.0f}% above baseline",
        "Traffic surge detected - volume {value:.0f}% higher than normal",
        "Record count anomaly - unexpected {value:.0f}% increase"
    ],
    "drop": [
        "Significant drop in record count - {value:.0f}% below expected",
        "Data volume dropped by {value:.0f}% - possible upstream issue",
        "Unexpected {value:.0f}% decrease in incoming records"
    ],
    "drift": [
        "Data distribution drift detected in column '{column}' - p-value {value:.4f}",
        "Schema drift detected - column '{column}' type mismatch",
        "Statistical drift in '{column}' exceeds threshold"
    ],
    "latency": [
        "Pipeline latency increased to {value:.0f}ms - {pct:.0f}% above SLA",
        "Processing time anomaly - latency at {value:.0f}ms vs {baseline:.0f}ms baseline",
        "Latency spike detected - {value:.0f}ms response time"
    ],
    "missing_data": [
        "Null percentage in '{column}' reached {value:.1f}% - above {threshold:.1f}% threshold",
        "Missing data detected - {value:.1f}% of records have null values",
        "Data completeness dropped to {value:.1f}%"
    ],
    "duplicate": [
        "Duplicate rate increased to {value:.1f}% - potential idempotency issue",
        "{value:.1f}% duplicate records detected in batch",
        "Deduplication alert - {value:.1f}% records are duplicates"
    ]
}


AI_INSIGHTS = [
    {
        "type": "root_cause",
        "title": "Root Cause: Schema Migration Impact",
        "content": "The increased latency in the Transaction Processing Pipeline correlates with a schema migration deployed at 14:30 UTC. The new schema added 3 additional columns that increased payload size by ~40%. The downstream consumer has not been updated to handle the new schema efficiently.\n\n**Impact**: Processing time increased from 120ms to 340ms average.\n**Affected Systems**: Payment gateway, fraud detection service.\n**Timeline**: Started at 14:30 UTC, ongoing.",
        "confidence": 0.92,
        "recommendations": [
            "Update downstream consumer to handle new schema efficiently",
            "Consider adding schema registry validation",
            "Implement backward-compatible schema evolution",
            "Add automated schema change notifications"
        ]
    },
    {
        "type": "root_cause",
        "title": "Root Cause: Upstream Service Degradation",
        "content": "The drop in record volume for User Activity Stream is caused by a degraded upstream API service. The service is returning 503 errors for approximately 30% of requests since 09:15 UTC.\n\n**Root Cause**: Memory leak in user-session-service (v2.4.1) causing OOM kills.\n**Impact**: ~30% data loss during affected period.\n**Blast Radius**: User analytics, recommendation engine, A/B testing platform.",
        "confidence": 0.87,
        "recommendations": [
            "Rollback user-session-service to v2.4.0",
            "Implement circuit breaker pattern for upstream calls",
            "Add dead letter queue for failed records",
            "Set up automated rollback triggers for error rate thresholds"
        ]
    },
    {
        "type": "summary",
        "title": "Daily Pipeline Health Summary",
        "content": "**Overall Health Score: 87/100**\n\nAcross 8 monitored pipelines, 6 are operating within normal parameters. 2 pipelines require attention:\n\n1. **Transaction Processing Pipeline** - Elevated latency (Warning)\n2. **Delivery Tracking ETL** - Increased null percentage (Warning)\n\nKey metrics:\n- Total records processed: 2.4M\n- Average quality score: 94.2%\n- Anomalies detected: 12 (8 auto-resolved)\n- SLA compliance: 96.8%",
        "confidence": 0.95,
        "recommendations": [
            "Review transaction pipeline latency SLA",
            "Investigate delivery data source for missing fields",
            "Schedule maintenance window for pipeline optimization"
        ]
    },
    {
        "type": "prediction",
        "title": "Prediction: Potential Failure in ML Feature Store",
        "content": "Based on trend analysis of the last 48 hours, the ML Feature Store Pipeline shows a gradual increase in processing time (+15% per hour). If this trend continues, the pipeline is predicted to breach its 500ms latency SLA within the next 6 hours.\n\n**Contributing Factors**:\n- Feature computation complexity increasing with data volume\n- Memory utilization trending upward (currently 78%)\n- Kafka consumer lag growing steadily",
        "confidence": 0.79,
        "recommendations": [
            "Scale up feature computation workers",
            "Optimize feature computation queries",
            "Consider implementing incremental feature computation",
            "Set up preemptive scaling triggers"
        ]
    },
    {
        "type": "recommendation",
        "title": "Optimization: Reduce Duplicate Processing",
        "content": "Analysis shows that the Clickstream Analytics pipeline processes an average of 8.3% duplicate records per batch. Implementing deduplication at the Kafka consumer level could reduce processing costs by approximately $2,400/month and improve downstream analytics accuracy.\n\n**Current Impact**:\n- Wasted compute: ~8.3% of processing resources\n- Storage overhead: ~120GB/month of redundant data\n- Analytics accuracy: Inflated metrics by 3-5%",
        "confidence": 0.91,
        "recommendations": [
            "Implement Kafka exactly-once semantics",
            "Add deduplication layer using Redis bloom filter",
            "Configure idempotent producers",
            "Set up duplicate rate monitoring alerts"
        ]
    }
]


def seed_pipelines(db: Session) -> List[Pipeline]:
    """Create initial pipeline records if they don't exist."""
    existing = db.query(Pipeline).count()
    if existing > 0:
        return db.query(Pipeline).all()
    
    pipelines = []
    for config in PIPELINE_CONFIGS:
        pipeline = Pipeline(
            name=config["name"],
            description=config["description"],
            source_type=config["source_type"],
            destination_type=config["destination_type"],
            owner=config["owner"],
            schedule=config["schedule"],
            status="healthy"
        )
        db.add(pipeline)
        pipelines.append(pipeline)
    
    db.commit()
    for p in pipelines:
        db.refresh(p)
    
    logger.info(f"Seeded {len(pipelines)} pipelines")
    return pipelines


def generate_pipeline_run(db: Session, pipeline: Pipeline, inject_anomaly: bool = False) -> PipelineRun:
    """Generate a simulated pipeline run with metrics."""
    now = datetime.utcnow()
    
    # Base metrics
    base_records = random.randint(5000, 50000)
    base_latency = random.uniform(50, 200)
    base_duration = random.uniform(5, 60)
    
    # Determine if this run has issues
    has_issue = inject_anomaly or random.random() < 0.15
    
    if has_issue:
        # Inject anomalies
        anomaly_kind = random.choice(["spike", "drop", "latency", "missing_data", "duplicate"])
        if anomaly_kind == "spike":
            base_records = int(base_records * random.uniform(3, 8))
        elif anomaly_kind == "drop":
            base_records = int(base_records * random.uniform(0.05, 0.3))
        elif anomaly_kind == "latency":
            base_latency = base_latency * random.uniform(3, 10)
            base_duration = base_duration * random.uniform(2, 5)
    
    failed = int(base_records * random.uniform(0, 0.05 if not has_issue else 0.15))
    skipped = int(base_records * random.uniform(0, 0.02 if not has_issue else 0.08))
    status = "success"
    
    if has_issue and random.random() < 0.3:
        status = "failed"
    elif has_issue:
        status = "warning"
    
    run = PipelineRun(
        pipeline_id=pipeline.id,
        status=status,
        records_processed=base_records,
        records_failed=failed,
        records_skipped=skipped,
        start_time=now - timedelta(seconds=base_duration),
        end_time=now,
        duration_seconds=round(base_duration, 2),
        latency_ms=round(base_latency, 2),
        error_message="Pipeline execution failed: timeout exceeded" if status == "failed" else None
    )
    db.add(run)
    db.flush()
    
    # Generate quality metrics
    if has_issue:
        null_pct = random.uniform(5, 30)
        dup_pct = random.uniform(3, 15)
        completeness = random.uniform(0.6, 0.85)
        accuracy = random.uniform(0.7, 0.9)
        consistency = random.uniform(0.65, 0.9)
        validity = random.uniform(0.7, 0.9)
    else:
        null_pct = random.uniform(0, 3)
        dup_pct = random.uniform(0, 2)
        completeness = random.uniform(0.92, 1.0)
        accuracy = random.uniform(0.95, 1.0)
        consistency = random.uniform(0.93, 1.0)
        validity = random.uniform(0.94, 1.0)
    
    timeliness = min(1.0, 200 / max(base_latency, 1))
    overall = (completeness + accuracy + consistency + timeliness + validity) / 5
    
    metric = DataQualityMetric(
        run_id=run.id,
        pipeline_id=pipeline.id,
        completeness_score=round(completeness, 4),
        accuracy_score=round(accuracy, 4),
        consistency_score=round(consistency, 4),
        timeliness_score=round(timeliness, 4),
        validity_score=round(validity, 4),
        overall_score=round(overall, 4),
        null_percentage=round(null_pct, 2),
        duplicate_percentage=round(dup_pct, 2),
        invalid_records=random.randint(0, 50 if has_issue else 5),
        schema_violations=random.randint(0, 10 if has_issue else 0),
        outlier_count=random.randint(0, 30 if has_issue else 3),
        measured_at=now
    )
    db.add(metric)
    
    # Update pipeline status
    if status == "failed":
        pipeline.status = "critical"
    elif has_issue:
        pipeline.status = "warning"
    else:
        pipeline.status = "healthy"
    pipeline.updated_at = now
    
    # Add event
    event = PipelineEvent(
        pipeline_id=pipeline.id,
        event_type=f"run_{status}",
        message=f"Pipeline run completed with status: {status}. Processed {base_records} records.",
        severity="critical" if status == "failed" else ("warning" if status == "warning" else "info"),
        metadata_json={"run_id": run.id, "records": base_records},
        created_at=now
    )
    db.add(event)
    
    # Generate anomaly if issue detected
    if has_issue:
        anomaly_type = random.choice(["spike", "drop", "latency", "missing_data", "duplicate", "drift"])
        templates = ANOMALY_DESCRIPTIONS.get(anomaly_type, ANOMALY_DESCRIPTIONS["spike"])
        template = random.choice(templates)
        
        try:
            desc = template.format(
                value=random.uniform(20, 200),
                column=random.choice(["user_id", "amount", "timestamp", "status", "category"]),
                pct=random.uniform(30, 150),
                baseline=random.uniform(80, 150),
                threshold=random.uniform(5, 10)
            )
        except (KeyError, IndexError):
            desc = f"Anomaly detected in pipeline: {anomaly_type}"
        
        severity = random.choice(["warning", "critical"])
        anomaly = Anomaly(
            pipeline_id=pipeline.id,
            anomaly_type=anomaly_type,
            severity=severity,
            description=desc,
            metric_name=random.choice(["record_count", "latency_ms", "null_percentage", "duplicate_rate"]),
            expected_value=round(random.uniform(100, 1000), 2),
            actual_value=round(random.uniform(1000, 5000), 2),
            deviation_score=round(random.uniform(2, 10), 2),
            detected_at=now,
            model_used=random.choice(["isolation_forest", "autoencoder", "z_score"])
        )
        db.add(anomaly)
        db.flush()
        
        # Create alert
        alert = Alert(
            pipeline_id=pipeline.id,
            title=f"{'⚠️' if severity == 'warning' else '🚨'} {anomaly_type.replace('_', ' ').title()} Detected - {pipeline.name}",
            message=desc,
            severity=severity,
            category=random.choice(["quality", "performance", "failure"]),
            created_at=now
        )
        db.add(alert)
        
        # Add anomaly event
        event2 = PipelineEvent(
            pipeline_id=pipeline.id,
            event_type="anomaly_detected",
            message=f"Anomaly detected: {desc}",
            severity=severity,
            metadata_json={"anomaly_type": anomaly_type},
            created_at=now
        )
        db.add(event2)
    
    db.commit()
    return run


def generate_ai_insights(db: Session):
    """Generate AI insights for the pipelines."""
    existing = db.query(AIInsight).count()
    if existing >= len(AI_INSIGHTS):
        return
    
    pipelines = db.query(Pipeline).all()
    if not pipelines:
        return
    
    for insight_data in AI_INSIGHTS:
        pipeline = random.choice(pipelines)
        insight = AIInsight(
            pipeline_id=pipeline.id,
            insight_type=insight_data["type"],
            title=insight_data["title"],
            content=insight_data["content"],
            confidence_score=insight_data["confidence"],
            recommendations=insight_data["recommendations"],
            model_used="gpt-4-analysis",
            generated_at=datetime.utcnow() - timedelta(hours=random.randint(0, 48))
        )
        db.add(insight)
    
    db.commit()
    logger.info(f"Generated {len(AI_INSIGHTS)} AI insights")


def generate_historical_data(db: Session, hours: int = 48):
    """Generate historical pipeline run data for charts and trends."""
    pipelines = db.query(Pipeline).all()
    if not pipelines:
        return
    
    existing_runs = db.query(PipelineRun).count()
    if existing_runs > 50:
        return
    
    logger.info(f"Generating {hours} hours of historical data for {len(pipelines)} pipelines...")
    
    now = datetime.utcnow()
    for pipeline in pipelines:
        for hour_offset in range(hours, 0, -1):
            # 1-3 runs per hour per pipeline
            num_runs = random.randint(1, 3)
            for _ in range(num_runs):
                time_offset = timedelta(hours=hour_offset, minutes=random.randint(0, 59))
                run_time = now - time_offset
                
                inject = random.random() < 0.12  # 12% chance of anomaly
                
                base_records = random.randint(5000, 50000)
                base_latency = random.uniform(50, 200)
                base_duration = random.uniform(5, 60)
                
                has_issue = inject
                if has_issue:
                    anomaly_kind = random.choice(["spike", "drop", "latency"])
                    if anomaly_kind == "spike":
                        base_records = int(base_records * random.uniform(3, 6))
                    elif anomaly_kind == "drop":
                        base_records = int(base_records * random.uniform(0.1, 0.3))
                    else:
                        base_latency *= random.uniform(3, 8)
                
                status = "success"
                if has_issue and random.random() < 0.3:
                    status = "failed"
                elif has_issue:
                    status = "warning"
                
                run = PipelineRun(
                    pipeline_id=pipeline.id,
                    status=status,
                    records_processed=base_records,
                    records_failed=int(base_records * random.uniform(0, 0.05)),
                    records_skipped=int(base_records * random.uniform(0, 0.02)),
                    start_time=run_time - timedelta(seconds=base_duration),
                    end_time=run_time,
                    duration_seconds=round(base_duration, 2),
                    latency_ms=round(base_latency, 2)
                )
                db.add(run)
                db.flush()
                
                if not has_issue:
                    completeness = random.uniform(0.92, 1.0)
                    accuracy = random.uniform(0.95, 1.0)
                    consistency = random.uniform(0.93, 1.0)
                    validity = random.uniform(0.94, 1.0)
                    null_pct = random.uniform(0, 3)
                    dup_pct = random.uniform(0, 2)
                else:
                    completeness = random.uniform(0.6, 0.85)
                    accuracy = random.uniform(0.7, 0.9)
                    consistency = random.uniform(0.65, 0.9)
                    validity = random.uniform(0.7, 0.9)
                    null_pct = random.uniform(5, 25)
                    dup_pct = random.uniform(3, 12)
                
                timeliness = min(1.0, 200 / max(base_latency, 1))
                overall = (completeness + accuracy + consistency + timeliness + validity) / 5
                
                metric = DataQualityMetric(
                    run_id=run.id,
                    pipeline_id=pipeline.id,
                    completeness_score=round(completeness, 4),
                    accuracy_score=round(accuracy, 4),
                    consistency_score=round(consistency, 4),
                    timeliness_score=round(timeliness, 4),
                    validity_score=round(validity, 4),
                    overall_score=round(overall, 4),
                    null_percentage=round(null_pct, 2),
                    duplicate_percentage=round(dup_pct, 2),
                    invalid_records=random.randint(0, 20 if has_issue else 3),
                    schema_violations=random.randint(0, 5 if has_issue else 0),
                    outlier_count=random.randint(0, 15 if has_issue else 2),
                    measured_at=run_time
                )
                db.add(metric)
                
                if has_issue:
                    anomaly_type = random.choice(["spike", "drop", "latency", "missing_data", "duplicate"])
                    anomaly = Anomaly(
                        pipeline_id=pipeline.id,
                        anomaly_type=anomaly_type,
                        severity=random.choice(["warning", "critical"]),
                        description=f"Historical anomaly: {anomaly_type} detected",
                        metric_name="record_count",
                        expected_value=round(random.uniform(100, 500), 2),
                        actual_value=round(random.uniform(500, 2000), 2),
                        deviation_score=round(random.uniform(2, 8), 2),
                        detected_at=run_time,
                        is_resolved=random.random() < 0.7,
                        resolved_at=run_time + timedelta(minutes=random.randint(5, 120)) if random.random() < 0.7 else None,
                        model_used=random.choice(["isolation_forest", "autoencoder", "z_score"])
                    )
                    db.add(anomaly)
    
    db.commit()
    logger.info("Historical data generation complete")
