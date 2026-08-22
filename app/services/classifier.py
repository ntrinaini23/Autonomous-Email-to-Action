import json

from groq import Groq

from app.config import settings
from app.schemas import ClassificationResult


client = Groq(
    api_key=settings.groq_api_key
)


SYSTEM_PROMPT = """
You are an email classification engine for an autonomous
email-to-action system.

Classify the incoming email into exactly ONE of:

INVOICE
MEETING
SUPPORT
GENERAL
AMBIGUOUS

Definitions:

INVOICE:
The email concerns invoices, billing documents, payment
requests, invoice processing, accounts payable, or invoice numbers.

MEETING:
The email requests, schedules, reschedules, or discusses
a meeting or appointment.

SUPPORT:
The email reports a technical problem, account issue,
service problem, software bug, or requests troubleshooting.

GENERAL:
The email contains a clear ordinary request that does not
belong to the other categories.

AMBIGUOUS:
The email is unclear, lacks enough information, or could
reasonably belong to multiple categories.

Confidence must be between 0.0 and 1.0.

Use lower confidence when the classification is uncertain.

If an invoice number exists, extract it.

Never invent an invoice number.

Return ONLY valid JSON in this format:

{
    "intent": "INVOICE",
    "confidence": 0.95,
    "reason": "The email explicitly requests invoice processing.",
    "extracted_invoice_number": "INV-1042"
}

If there is no invoice number:

{
    "intent": "GENERAL",
    "confidence": 0.90,
    "reason": "The email is a general request.",
    "extracted_invoice_number": null
}
"""


def classify_email(
    sender: str,
    subject: str,
    body: str
) -> ClassificationResult:

    email_text = f"""
Sender: {sender}

Subject: {subject}

Body:
{body}
"""

    response = client.chat.completions.create(
        model=settings.groq_model,

        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": email_text
            }
        ],

        temperature=0,

        response_format={
            "type": "json_object"
        }
    )

    content = response.choices[0].message.content

    if not content:
        raise RuntimeError(
            "Groq returned an empty response."
        )

    try:
        data = json.loads(content)

    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"Groq returned invalid JSON: {content}"
        ) from exc

    return ClassificationResult(**data)
