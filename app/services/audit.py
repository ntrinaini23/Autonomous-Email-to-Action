from sqlalchemy.orm import Session

from app.models import AuditLog


def log_event(
    db: Session,
    email_id: int,
    event: str,
    intent: str | None = None,
    confidence: float | None = None,
    action: str | None = None,
    reason: str | None = None,
):
    audit = AuditLog(
        email_id=email_id,
        event=event,
        intent=intent,
        confidence=confidence,
        action=action,
        reason=reason,
    )

    db.add(audit)
    db.commit()
    db.refresh(audit)

    return audit
