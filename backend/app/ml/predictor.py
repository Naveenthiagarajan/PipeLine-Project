"""Failure Prediction Engine."""
import numpy as np
import random
from typing import List, Dict, Any
from app.core.logging_config import logger


class FailurePredictor:
    """Predicts potential pipeline failures based on trend analysis."""
    
    def predict_failure(self, pipeline_id: int, pipeline_name: str, recent_metrics: List[Dict]) -> Dict[str, Any]:
        """Predict failure probability for a pipeline based on recent metrics."""
        if not recent_metrics:
            return {
                "pipeline_id": pipeline_id,
                "pipeline_name": pipeline_name,
                "failure_probability": 0.05,
                "risk_level": "low",
                "predicted_issues": [],
                "next_predicted_failure": None,
                "contributing_factors": []
            }
        
        # Analyze trends
        latencies = [m.get("latency_ms", 100) for m in recent_metrics]
        scores = [m.get("overall_score", 1.0) for m in recent_metrics]
        null_pcts = [m.get("null_percentage", 0) for m in recent_metrics]
        
        # Calculate trend indicators
        latency_trend = self._calculate_trend(latencies)
        score_trend = self._calculate_trend(scores)
        null_trend = self._calculate_trend(null_pcts)
        
        # Compute failure probability
        prob = 0.05  # base probability
        issues = []
        factors = []
        
        if latency_trend > 0.1:
            prob += 0.2
            issues.append("Increasing latency trend detected")
            factors.append({"factor": "Latency Trend", "impact": "high", "value": f"+{latency_trend:.1%} per interval"})
        
        if score_trend < -0.05:
            prob += 0.25
            issues.append("Declining quality score")
            factors.append({"factor": "Quality Decline", "impact": "high", "value": f"{score_trend:.1%} per interval"})
        
        if null_trend > 0.05:
            prob += 0.15
            issues.append("Increasing null percentage")
            factors.append({"factor": "Missing Data Trend", "impact": "medium", "value": f"+{null_trend:.1%} per interval"})
        
        avg_score = np.mean(scores) if scores else 1.0
        if avg_score < 0.8:
            prob += 0.15
            issues.append("Below-threshold quality score")
            factors.append({"factor": "Low Quality Baseline", "impact": "medium", "value": f"{avg_score:.2%} average"})
        
        prob = min(prob, 0.95)
        
        risk_level = "low"
        if prob > 0.6:
            risk_level = "critical"
        elif prob > 0.35:
            risk_level = "high"
        elif prob > 0.15:
            risk_level = "medium"
        
        predicted_time = None
        if prob > 0.3:
            hours = max(1, int((1 - prob) * 24))
            predicted_time = f"Within {hours} hours"
        
        return {
            "pipeline_id": pipeline_id,
            "pipeline_name": pipeline_name,
            "failure_probability": round(prob, 3),
            "risk_level": risk_level,
            "predicted_issues": issues,
            "next_predicted_failure": predicted_time,
            "contributing_factors": factors
        }
    
    def _calculate_trend(self, values: List[float]) -> float:
        """Calculate linear trend coefficient."""
        if len(values) < 3:
            return 0.0
        x = np.arange(len(values))
        try:
            coeffs = np.polyfit(x, values, 1)
            return float(coeffs[0]) / max(np.mean(values), 0.001)
        except Exception:
            return 0.0


predictor = FailurePredictor()
