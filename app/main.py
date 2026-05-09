"""Minimal FastAPI starter app for the Parcel Wing Python SDK."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from parcelwing import ParcelWing, ParcelWingError, is_parcelwing_error

load_dotenv()

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
DEFAULT_BASE_URL = "https://parcelwing.com"

app = FastAPI(
    title="Parcel Wing Python Example",
    summary="A minimal starter app for sending email with the Parcel Wing Python SDK.",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class SendEmailRequest(BaseModel):
    api_key: Optional[str] = Field(default=None, alias="apiKey")
    base_url: Optional[str] = Field(default=None, alias="baseUrl")
    from_email: str = Field(alias="from")
    to: str
    subject: str
    text: Optional[str] = None
    html: Optional[str] = None
    reply_to: Optional[str] = Field(default=None, alias="replyTo")


class SendEmailResponse(BaseModel):
    ok: bool
    message: str
    result: List[Dict[str, Any]]


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/config")
def get_config() -> Dict[str, Union[bool, str]]:
    return {
        "hasEnvApiKey": bool(os.getenv("PARCELWING_API_KEY")),
        "defaultBaseUrl": os.getenv("PARCELWING_BASE_URL", DEFAULT_BASE_URL),
    }


@app.post("/api/send-test-email", response_model=SendEmailResponse, status_code=202)
def send_test_email(payload: SendEmailRequest) -> SendEmailResponse:
    api_key = clean(payload.api_key) or os.getenv("PARCELWING_API_KEY", "")
    base_url = clean(payload.base_url) or os.getenv("PARCELWING_BASE_URL", DEFAULT_BASE_URL)
    text = clean(payload.text)
    html = clean(payload.html)

    validation_error = validate_payload(
        api_key=api_key,
        from_email=payload.from_email,
        to=payload.to,
        subject=payload.subject,
        text=text,
        html=html,
    )
    if validation_error:
        raise HTTPException(status_code=400, detail=validation_error)

    recipients = normalize_recipients(payload.to)

    try:
        with ParcelWing(api_key=api_key, base_url=base_url, timeout=30.0) as client:
            result = client.emails.send(
                from_=payload.from_email.strip(),
                to=recipients[0] if len(recipients) == 1 else recipients,
                subject=payload.subject.strip(),
                text=text or None,
                html=html or None,
                reply_to=clean(payload.reply_to) or None,
                tags={"source": "parcelwing-python-example"},
            )
    except ParcelWingError as error:
        raise HTTPException(
            status_code=error.status or 502,
            detail={
                "message": str(error),
                "type": error.type,
                "code": error.code,
                "status": error.status,
                "requestId": error.request_id,
                "details": error.details,
            },
        ) from error
    except Exception as error:
        if is_parcelwing_error(error):
            raise HTTPException(status_code=error.status or 502, detail=str(error)) from error
        raise HTTPException(status_code=500, detail=str(error)) from error

    return SendEmailResponse(
        ok=True,
        message="Email queued successfully.",
        result=result,
    )


def clean(value: Optional[str]) -> str:
    return value.strip() if isinstance(value, str) else ""


def normalize_recipients(value: str) -> List[str]:
    return [recipient.strip() for recipient in value.split(",") if recipient.strip()]


def validate_payload(
    *,
    api_key: str,
    from_email: str,
    to: str,
    subject: str,
    text: str,
    html: str,
) -> Optional[str]:
    if not api_key.strip():
        return "Enter a Parcel Wing API key."
    if not clean(from_email):
        return "Enter a sender address from a verified sending domain."
    if not normalize_recipients(to):
        return "Enter at least one recipient email address."
    if not clean(subject):
        return "Enter a subject."
    if not text and not html:
        return "Enter a plain text or HTML message body."
    return None
