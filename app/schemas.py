from typing import Optional

from pydantic import BaseModel, Field


class EmailInput(BaseModel):
    sender: str
    subject: str
    body: str


class ClassificationResult(BaseModel):
    intent: str = Field(
        description="Classified email intent"
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    reason: str

    extracted_invoice_number: Optional[str] = None


class EmailResponse(BaseModel):
    id: int
    sender: str
    subject: str
    body: str

    intent: Optional[str]
    confidence: Optional[float]

    status: str
    action: Optional[str]
    action_result: Optional[str]

