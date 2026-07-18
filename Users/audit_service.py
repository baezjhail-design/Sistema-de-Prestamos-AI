from datetime import datetime
from sqlalchemy.orm import Session
from database.models import AuditLog


class AuditService:
    def __init__(self, session: Session):
        self.session = session

    def log_action(
        self,
        actor_username: str,
        action: str,
        entity: str,
        entity_id: str | None = None,
        details: str | None = None,
        commit: bool = True,
    ) -> AuditLog:
        audit = AuditLog(
            actor_username=actor_username,
            action=action,
            entity=entity,
            entity_id=entity_id,
            details=details,
            timestamp=datetime.utcnow(),
        )
        self.session.add(audit)
        if commit:
            self.session.commit()
        return audit

    def get_recent_audit(self, limit: int = 50):
        return (
            self.session.query(AuditLog)
            .order_by(AuditLog.timestamp.desc())
            .limit(limit)
            .all()
        )
