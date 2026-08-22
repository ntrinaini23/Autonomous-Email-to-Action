from dataclasses import dataclass
from typing import Optional


@dataclass
class ActionResult:
    action: str
    status: str
    message: str


def process_invoice(
    invoice_number: Optional[str]
) -> ActionResult:

    if not invoice_number:
        return ActionResult(
            action="PROCESS_INVOICE",
            status="FAILED",
            message="Invoice number was not found."
        )

    return ActionResult(
        action="PROCESS_INVOICE",
        status="SUCCESS",
        message=f"Invoice {invoice_number} queued for processing."
    )


def create_meeting_task(
    subject: str,
    body: str
) -> ActionResult:

    return ActionResult(
        action="CREATE_MEETING_TASK",
        status="SUCCESS",
        message="Meeting request converted into a scheduling task."
    )


def create_support_ticket(
    subject: str,
    body: str
) -> ActionResult:

    return ActionResult(
        action="CREATE_SUPPORT_TICKET",
        status="SUCCESS",
        message="Support request converted into a support ticket."
    )


def record_general_request(
    subject: str,
    body: str
) -> ActionResult:

    return ActionResult(
        action="RECORD_GENERAL_REQUEST",
        status="SUCCESS",
        message="General request recorded for processing."
    )


def request_human_review(
    reason: str
) -> ActionResult:

    return ActionResult(
        action="HUMAN_REVIEW",
        status="PENDING",
        message=f"Human review required: {reason}"
    )


def execute_action(
    intent: str,
    confidence: float,
    subject: str,
    body: str,
    invoice_number: Optional[str],
    threshold: float
) -> ActionResult:

    # Safety gate:
    # Low-confidence classifications never execute
    # automatic actions.

    if confidence < threshold:
        return request_human_review(
            "Classification confidence is below "
            "the configured threshold."
        )

    if intent == "INVOICE":
        return process_invoice(
            invoice_number
        )

    if intent == "MEETING":
        return create_meeting_task(
            subject,
            body
        )

    if intent == "SUPPORT":
        return create_support_ticket(
            subject,
            body
        )

    if intent == "GENERAL":
        return record_general_request(
            subject,
            body
        )

    return request_human_review(
        "Email intent is ambiguous or unsupported."
    )
