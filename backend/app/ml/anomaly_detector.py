"""ML-based Anomaly Detection Engine using Isolation Forest."""
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import List, Dict, Any, Tuple
from app.core.logging_config import logger


class AnomalyDetector:
    """Detects anomalies in pipeline metrics using Isolation Forest."""
    
    def __init__(self, contamination: float = 0.1):
        self.model = IsolationForest(contamination=contamination, random_state=42, n_estimators=100)
        self.scaler = StandardScaler()
        self.is_fitted = False
    
    def prepare_features(self, metrics: List[Dict[str, Any]]) -> np.ndarray:
        """Extract numerical features from pipeline metrics."""
        features = []
        for m in metrics:
            features.append([
                m.get("records_processed", 0),
                m.get("latency_ms", 0),
                m.get("null_percentage", 0),
                m.get("duplicate_percentage", 0),
                m.get("overall_score", 1.0),
                m.get("records_failed", 0),
                m.get("duration_seconds", 0)
            ])
        return np.array(features) if features else np.array([]).reshape(0, 7)
    
    def fit(self, metrics: List[Dict[str, Any]]):
        """Train the anomaly detection model on historical data."""
        X = self.prepare_features(metrics)
        if X.shape[0] < 10:
            logger.warning("Not enough data to train anomaly detector")
            return
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled)
        self.is_fitted = True
        logger.info(f"Anomaly detector trained on {X.shape[0]} samples")
    
    def predict(self, metrics: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Predict anomalies in new data points."""
        if not self.is_fitted:
            return [{"is_anomaly": False, "score": 0.0} for _ in metrics]
        
        X = self.prepare_features(metrics)
        if X.shape[0] == 0:
            return []
        
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        scores = self.model.decision_function(X_scaled)
        
        results = []
        for i, (pred, score) in enumerate(zip(predictions, scores)):
            results.append({
                "is_anomaly": pred == -1,
                "anomaly_score": float(-score),
                "metrics": metrics[i] if i < len(metrics) else {}
            })
        
        return results
    
    def detect_from_run_data(self, run_data: Dict[str, Any]) -> Dict[str, Any]:
        """Quick anomaly check for a single pipeline run (rule-based fallback)."""
        anomalies = []
        
        if run_data.get("latency_ms", 0) > 500:
            anomalies.append({"type": "latency", "severity": "warning", "detail": f"High latency: {run_data['latency_ms']:.0f}ms"})
        if run_data.get("latency_ms", 0) > 1000:
            anomalies[-1]["severity"] = "critical"
        
        if run_data.get("null_percentage", 0) > 10:
            anomalies.append({"type": "missing_data", "severity": "warning", "detail": f"High null rate: {run_data['null_percentage']:.1f}%"})
        
        if run_data.get("duplicate_percentage", 0) > 5:
            anomalies.append({"type": "duplicate", "severity": "warning", "detail": f"High duplicate rate: {run_data['duplicate_percentage']:.1f}%"})
        
        if run_data.get("overall_score", 1.0) < 0.7:
            anomalies.append({"type": "quality_drop", "severity": "critical", "detail": f"Quality score dropped to {run_data['overall_score']:.2%}"})
        
        records = run_data.get("records_processed", 0)
        if records > 0 and run_data.get("records_failed", 0) / records > 0.1:
            anomalies.append({"type": "failure_rate", "severity": "critical", "detail": f"Failure rate: {run_data['records_failed']/records:.1%}"})
        
        return {"anomalies": anomalies, "has_anomaly": len(anomalies) > 0}


detector = AnomalyDetector()
