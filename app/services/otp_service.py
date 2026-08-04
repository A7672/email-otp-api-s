import secrets
import uuid

from datetime import datetime, timedelta

from app.core.config import settings
from app.core.security import protect_otp


def generate_otp() -> str:

    return f"{secrets.randbelow(1_000_000):06d}"


def generate_session_id() -> str:

    return str(uuid.uuid4())


def get_session_expiry() -> datetime:

    return (
        datetime.utcnow()
        + timedelta(
            minutes=settings.OTP_SESSION_MINUTES
        )
    )


def get_otp_expiry() -> datetime:

    return (
        datetime.utcnow()
        + timedelta(
            minutes=settings.OTP_EXPIRY_MINUTES
        )
    )


def hash_otp(otp: str) -> str:

    return protect_otp(otp)