from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, status

from app.core.config import settings
from app.core.security import verify_otp
from app.schemas.otp import ResendOtpRequest, SendOtpRequest, VerifyOtpRequest
from app.services.email_service import send_otp_email
from app.services.otp_service import (
    generate_otp,
    generate_session_id,
    get_otp_expiry,
    get_session_expiry,
    hash_otp,
)

router = APIRouter(prefix="/api/otp", tags=["Email OTP"])

SESSION_STORE: dict[str, dict] = {}


@router.post("/send", status_code=status.HTTP_201_CREATED)
def send_otp(payload: SendOtpRequest):
    session_id = generate_session_id()
    otp_code = generate_otp()
    otp_hash = hash_otp(otp_code)

    send_result = send_otp_email(payload.email, otp_code)
    if send_result["status"] == "failed":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Failed to send OTP email. Check SMTP config or enable EMAIL_DEBUG for local testing.",
        )

    SESSION_STORE[session_id] = {
        "email": payload.email,
        "expires_at": get_session_expiry(),
        "attempt_count": 0,
        "resend_count": 0,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "otp_hash": otp_hash,
        "otp_expires_at": get_otp_expiry(),
        "is_used": False,
    }

    return {
        "message": "OTP generated successfully",
        "session_id": session_id,
        "otp": otp_code,
        "email_status": send_result["status"],
    }


@router.post("/verify")
def verify(payload: VerifyOtpRequest):
    session = SESSION_STORE.get(payload.session_id)
    if not session or not session["is_active"]:
        raise HTTPException(status_code=404, detail="Session not found")

    if session["expires_at"] < datetime.utcnow():
        session["is_active"] = False
        raise HTTPException(status_code=410, detail="OTP session expired")

    if session["otp_expires_at"] < datetime.utcnow() or session["is_used"]:
        raise HTTPException(status_code=410, detail="OTP expired")

    if session["attempt_count"] >= settings.OTP_MAX_ATTEMPTS:
        session["is_active"] = False
        raise HTTPException(status_code=429, detail="Too many attempts")

    if not verify_otp(payload.otp, session["otp_hash"]):
        session["attempt_count"] += 1
        raise HTTPException(status_code=400, detail="Invalid OTP")

    session["is_used"] = True
    session["is_active"] = False
    return {"message": "OTP verified successfully"}


@router.post("/resend")
def resend(payload: ResendOtpRequest):
    session = SESSION_STORE.get(payload.session_id)
    if not session or not session["is_active"]:
        raise HTTPException(status_code=404, detail="Session not found")

    if session["expires_at"] < datetime.utcnow():
        session["is_active"] = False
        raise HTTPException(status_code=410, detail="OTP session expired")

    if session["resend_count"] >= settings.OTP_MAX_RESENDS:
        raise HTTPException(status_code=429, detail="Too many resends")

    now = datetime.utcnow()
    cooldown_seconds = settings.OTP_RESEND_COOLDOWN_SECONDS
    if session["created_at"] and now - session["created_at"] < timedelta(seconds=cooldown_seconds):
        raise HTTPException(status_code=429, detail="Resend cooldown active")

    otp_code = generate_otp()
    otp_hash = hash_otp(otp_code)

    send_result = send_otp_email(session["email"], otp_code)
    if send_result["status"] == "failed":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to resend OTP email: {send_result['reason']}",
        )

    session["otp_hash"] = otp_hash
    session["otp_expires_at"] = get_otp_expiry()
    session["is_used"] = False
    session["resend_count"] += 1
    session["attempt_count"] = 0
    session["created_at"] = datetime.utcnow()

    return {
        "message": "OTP resent successfully",
        "session_id": payload.session_id,
        "email_status": send_result["status"],
        "email_recipient": session["email"],
    }
