"""Alert Engine - manages alert generation and lifecycle."""
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.models import Alert, Pipeline
from app.core.logging_config import logger


def create_alert(db: Session, pipeline_id: int, title: str, message: str, severity: str = "warning", category: str = "quality"):
    """Create a new alert."""
    alert = Alert(
        pipeline_id=pipeline_id,
        title=title,
        message=message,
        severity=severity,
        category=category,
        created_at=datetime.utcnow()
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    logger.info(f"Alert created: {title}")
    return alert


def acknowledge_alert(db: Session, alert_id: int, user: str = "system"):
    """Acknowledge an alert."""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert:
        alert.is_acknowledged = True
        alert.acknowledged_by = user
        alert.acknowledged_at = datetime.utcnow()
        db.commit()
        logger.info(f"Alert {alert_id} acknowledged by {user}")
    return alert
