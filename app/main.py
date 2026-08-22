from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Email, AuditLog
from app.schemas import EmailInput, EmailResponse
from app.services.processor import process_email


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

Base.metadata.create_all(bind=engine)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="Autonomous Email-to-Action Agent",
    description=(
        "AI-powered email classification and autonomous "
        "action processing system using Groq."
    ),
    version="1.0.0",
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# STATIC FILES
# ============================================================

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static",
)


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():
    return {
        "application": "Autonomous Email-to-Action Agent",
        "status": "running",
        "version": "1.0.0",
        "docs": "/docs",
        "dashboard": "/dashboard",
    }


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# ============================================================
# DASHBOARD
# ============================================================

@app.get("/dashboard")
def dashboard():
    return FileResponse(
        "app/static/index.html"
    )


# ============================================================
# PROCESS EMAIL
# ============================================================

@app.post(
    "/emails/process",
    response_model=EmailResponse,
)
def process_incoming_email(
    email_input: EmailInput,
    db: Session = Depends(get_db),
):
    try:

        result = process_email(
            db=db,
            email_input=email_input,
        )

        return result

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=f"Email processing failed: {str(exc)}",
        )


# ============================================================
# GET ALL EMAILS
# ============================================================

@app.get("/emails")
def get_emails(
    db: Session = Depends(get_db),
):
    emails = (
        db.query(Email)
        .order_by(Email.created_at.desc())
        .all()
    )

    return emails


# ============================================================
# GET SINGLE EMAIL
# ============================================================

@app.get("/emails/{email_id}")
def get_email(
    email_id: int,
    db: Session = Depends(get_db),
):
    email = (
        db.query(Email)
        .filter(
            Email.id == email_id
        )
        .first()
    )

    if email is None:

        raise HTTPException(
            status_code=404,
            detail="Email not found",
        )

    return email


# ============================================================
# GET EMAIL AUDIT TRAIL
# ============================================================

@app.get("/emails/{email_id}/audit")
def get_email_audit(
    email_id: int,
    db: Session = Depends(get_db),
):

    # First make sure the email exists

    email = (
        db.query(Email)
        .filter(
            Email.id == email_id
        )
        .first()
    )

    if email is None:

        raise HTTPException(
            status_code=404,
            detail="Email not found",
        )

    # Retrieve audit records

    logs = (
        db.query(AuditLog)
        .filter(
            AuditLog.email_id == email_id
        )
        .order_by(
            AuditLog.created_at.asc()
        )
        .all()
    )

    return logs
