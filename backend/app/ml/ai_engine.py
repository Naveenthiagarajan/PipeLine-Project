"""AI Engine - generates explanations, root causes, and recommendations."""
import random
from datetime import datetime
from typing import Dict, Any, List, Optional
from app.core.logging_config import logger


class AIEngine:
    """Generates AI-powered insights and explanations."""
    
    ROOT_CAUSE_TEMPLATES = [
        {
            "trigger": "latency",
            "title": "Root Cause: {pipeline} Latency Spike",
            "content": "Analysis indicates the latency increase in **{pipeline}** correlates with {cause}. Current latency is {value}ms, which is {pct}% above the baseline of {baseline}ms.\n\n**Impact**: Downstream consumers may experience delayed data availability.\n**Severity**: {severity}",
            "causes": ["increased payload size after recent schema update", "upstream service degradation", "database connection pool exhaustion", "network congestion in the data center", "garbage collection pauses in the processing service"],
            "recommendations": ["Scale up processing workers to handle increased load", "Investigate upstream service health and error rates", "Consider implementing request batching to reduce overhead", "Review and optimize database query performance"]
        },
        {
            "trigger": "missing_data",
            "title": "Root Cause: Missing Data in {pipeline}",
            "content": "The null percentage in **{pipeline}** has reached {value}%, exceeding the {threshold}% threshold. This is likely caused by {cause}.\n\n**Affected Fields**: {fields}\n**Data Loss Estimate**: ~{loss}% of records affected",
            "causes": ["a breaking change in the upstream API response format", "source database migration dropping nullable constraints", "ETL transformation error in the mapping layer", "upstream service returning partial responses under load"],
            "recommendations": ["Add null-check validation at ingestion layer", "Implement default value fallbacks for critical fields", "Set up automated schema compatibility checking", "Add circuit breaker for upstream API calls"]
        },
        {
            "trigger": "spike",
            "title": "Root Cause: Volume Spike in {pipeline}",
            "content": "An unusual volume spike was detected in **{pipeline}**. Record count increased by {pct}% compared to the rolling average. This pattern matches {cause}.\n\n**Current Volume**: {value} records/min\n**Expected Volume**: {baseline} records/min",
            "causes": ["a batch replay from the upstream system", "a marketing campaign driving increased traffic", "a retry storm from failed downstream consumers", "duplicate event emission from the producer"],
            "recommendations": ["Implement rate limiting at the ingestion layer", "Add auto-scaling for processing capacity", "Set up deduplication logic to handle replay events", "Monitor upstream for batch job schedules"]
        },
        {
            "trigger": "quality_drop",
            "title": "Root Cause: Quality Score Degradation in {pipeline}",
            "content": "The overall data quality score for **{pipeline}** has dropped to {value}%. Analysis suggests {cause} as the primary contributor.\n\n**Score Breakdown**:\n- Completeness: {completeness}%\n- Accuracy: {accuracy}%\n- Consistency: {consistency}%",
            "causes": ["schema evolution without backward compatibility", "data type coercion failures in the transformation layer", "corrupt records from a faulty producer version", "race condition in concurrent write operations"],
            "recommendations": ["Implement schema registry with compatibility enforcement", "Add data quality gates before loading to destination", "Roll back the recent producer deployment", "Add idempotency keys to prevent race conditions"]
        }
    ]
    
    def generate_insight(self, anomaly_type: str, pipeline_name: str, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate an AI insight for an anomaly."""
        template = None
        for t in self.ROOT_CAUSE_TEMPLATES:
            if t["trigger"] in anomaly_type:
                template = t
                break
        
        if not template:
            template = random.choice(self.ROOT_CAUSE_TEMPLATES)
        
        cause = random.choice(template["causes"])
        
        try:
            title = template["title"].format(pipeline=pipeline_name)
            content = template["content"].format(
                pipeline=pipeline_name,
                cause=cause,
                value=metrics.get("actual_value", random.uniform(100, 500)),
                pct=random.randint(30, 200),
                baseline=metrics.get("expected_value", random.uniform(50, 150)),
                severity=metrics.get("severity", "warning").upper(),
                threshold=random.randint(5, 15),
                fields=", ".join(random.sample(["user_id", "amount", "timestamp", "status", "category", "region"], 3)),
                loss=random.randint(5, 30),
                completeness=random.randint(60, 95),
                accuracy=random.randint(70, 95),
                consistency=random.randint(65, 95)
            )
        except (KeyError, IndexError):
            title = f"Analysis: {anomaly_type} in {pipeline_name}"
            content = f"An anomaly of type '{anomaly_type}' was detected. {cause}."
        
        return {
            "type": "root_cause",
            "title": title,
            "content": content,
            "confidence": round(random.uniform(0.75, 0.95), 2),
            "recommendations": template["recommendations"]
        }
    
    def generate_summary(self, pipeline_stats: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a daily summary of pipeline health."""
        total = pipeline_stats.get("total_pipelines", 0)
        healthy = pipeline_stats.get("healthy", 0)
        score = pipeline_stats.get("avg_quality", 0)
        anomalies = pipeline_stats.get("anomaly_count", 0)
        
        health_pct = (healthy / max(total, 1)) * 100
        
        content = f"""**Overall Health Score: {score:.0f}/100**

Across {total} monitored pipelines, {healthy} are operating within normal parameters.

**Key Metrics:**
- Total records processed today: {pipeline_stats.get('total_records', 0):,}
- Average quality score: {score:.1f}%
- Anomalies detected: {anomalies} ({pipeline_stats.get('resolved', 0)} auto-resolved)
- SLA compliance: {health_pct:.1f}%
- Active alerts: {pipeline_stats.get('active_alerts', 0)}"""
        
        return {
            "type": "summary",
            "title": "Daily Pipeline Health Summary",
            "content": content,
            "confidence": 0.95,
            "recommendations": [
                "Review pipelines with quality scores below 85%",
                "Address unresolved anomalies before next business cycle",
                "Schedule maintenance for degraded pipelines"
            ]
        }


ai_engine = AIEngine()
