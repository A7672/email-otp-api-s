import hashlib
import hmac

from app.core.config import settings


def protect_otp(otp: str) -> str:

    return hmac.new(
        settings.OTP_SECRET.encode(),
        otp.encode(),
        hashlib.sha256
    ).hexdigest()


def verify_otp(
    otp: str,
    stored_hash: str
) -> bool:

    generated_hash = protect_otp(otp)

    return hmac.compare_digest(
        generated_hash,
        stored_hash
    )