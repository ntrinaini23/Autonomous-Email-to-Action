from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    DateTime
)

from app.database import Base


class Email(Base):
    __tablename__ = "emails"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    sender = Column(
        String,
        nullable=False
    )

    subject = Column(
        String,
        nullable=False
    )

    body = Column(
        Text,
        nullable=False
    )

    intent = Column(
        String,
        nullable=True
    )

    confidence = Column(
        Float,
        nullable=True
    )

    extracted_invoice_number = Column(
        String,
        nullable=True
    )

    status = Column(
        String,
        default="received"
    )

    action = Column(
        String,
        nullable=True
    )

    action_result = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    email_id = Column(
        Integer,
        nullable=False
    )

    event = Column(
        String,
        nullable=False
    )

    intent = Column(
        String,
        nullable=True
    )

    confidence = Column(
        Float,
        nullable=True
    )

    action = Column(
        String,
        nullable=True
    )

    reason = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

