from sqlalchemy.orm import Session

from app.config import settings
from app.models import Email
from app.schemas import EmailInput

from app.services.classifier import classify_email
from app.services.actions import execute_action
from app.services.audit import log_event


def process_email(
    db: Session,
    email_input: EmailInput
):
    # --------------------------------------------------
    # 1. Store incoming email
    # --------------------------------------------------

    email = Email(
        sender=email_input.sender,
        subject=email_input.subject,
        body=email_input.body,
        status="received",
    )

    db.add(email)
    db.commit()
    db.refresh(email)

    log_event(
        db=db,
        email_id=email.id,
        event="EMAIL_RECEIVED",
    )

    # --------------------------------------------------
    # 2. Classify email using Groq
    # --------------------------------------------------

    classification = classify_email(
        sender=email_input.sender,
        subject=email_input.subject,
        body=email_input.body,
    )

    email.intent = classification.intent
    email.confidence = classification.confidence
    email.extracted_invoice_number = (
        classification.extracted_invoice_number
    )

    db.commit()

    log_event(
        db=db,
        email_id=email.id,
        event="EMAIL_CLASSIFIED",
        intent=classification.intent,
        confidence=classification.confidence,
        reason=classification.reason,
    )

    # --------------------------------------------------
    # 3. Execute action or request human review
    # --------------------------------------------------

    action_result = execute_action(
        intent=classification.intent,
        confidence=classification.confidence,
        subject=email_input.subject,
        body=email_input.body,
        invoice_number=classification.extracted_invoice_number,
        threshold=settings.confidence_threshold,
    )

    # --------------------------------------------------
    # 4. Store action result
    # --------------------------------------------------

    email.action = action_result.action
    email.action_result = action_result.message

    if action_result.status == "SUCCESS":
        email.status = "completed"

    elif action_result.status == "PENDING":
        email.status = "human_review"

    else:
        email.status = "failed"

    db.commit()
    db.refresh(email)

    # --------------------------------------------------
    # 5. Audit the action
    # --------------------------------------------------

    log_event(
        db=db,
        email_id=email.id,
        event="ACTION_EXECUTED",
        intent=classification.intent,
        confidence=classification.confidence,
        action=action_result.action,
        reason=action_result.message,
    )

    return email
