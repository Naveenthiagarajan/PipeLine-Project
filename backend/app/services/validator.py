"""Data Quality Validation Engine."""
from typing import Dict, Any


class DataValidator:
    """Validates incoming data against quality rules."""
    
    def validate_completeness(self, record_count, null_count, total_fields):
        if total_fields == 0:
            return 1.0
        return max(0, 1 - (null_count / max(total_fields, 1)))
    
    def validate_accuracy(self, invalid_count, total_records):
        if total_records == 0:
            return 1.0
        return max(0, 1 - (invalid_count / total_records))
    
    def validate_consistency(self, schema_violations, total_records):
        if total_records == 0:
            return 1.0
        return max(0, 1 - (schema_violations / total_records))
    
    def validate_timeliness(self, latency_ms, sla_ms=200):
        if latency_ms <= sla_ms:
            return 1.0
        return max(0, sla_ms / latency_ms)
    
    def validate_uniqueness(self, duplicate_count, total_records):
        if total_records == 0:
            return 1.0
        return max(0, 1 - (duplicate_count / total_records))
    
    def run_validation(self, pipeline_type, metrics):
        results = {
            "completeness": self.validate_completeness(metrics.get("record_count", 0), metrics.get("null_count", 0), metrics.get("total_fields", 1)),
            "accuracy": self.validate_accuracy(metrics.get("invalid_count", 0), metrics.get("record_count", 1)),
            "consistency": self.validate_consistency(metrics.get("schema_violations", 0), metrics.get("record_count", 1)),
            "timeliness": self.validate_timeliness(metrics.get("latency_ms", 100)),
            "uniqueness": self.validate_uniqueness(metrics.get("duplicate_count", 0), metrics.get("record_count", 1)),
            "issues": []
        }
        results["overall_score"] = sum([results["completeness"], results["accuracy"], results["consistency"], results["timeliness"], results["uniqueness"]]) / 5
        return results

validator = DataValidator()
