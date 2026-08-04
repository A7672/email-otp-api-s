import smtplib

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.core.config import settings


def send_otp_email(
    recipient_email: str,
    otp: str
):
    smtp_is_placeholder = (
        settings.SMTP_HOST in {"", "your-smtp-host"}
        or settings.SMTP_USERNAME in {"", "yourgmail@gmail.com"}
        or settings.SMTP_PASSWORD in {"", "your-gmail-app-password"}
        or settings.SMTP_FROM_EMAIL in {"", "yourgmail@gmail.com"}
    )

    if smtp_is_placeholder:
        if settings.EMAIL_DEBUG:
            return {
                "status": "sent",
                "recipient": recipient_email,
                "otp": otp,
            }

        return {
            "status": "failed",
            "recipient": recipient_email,
            "otp": otp,
            "reason": (
                "SMTP is not configured. Update .env with a valid SMTP host, username, password, and from email. "
                "For Gmail use smtp.gmail.com, your Gmail address, and an App Password."
            ),
        }

    subject = "Your OTP for transaction"

    body = f"""
Dear
Customer,

Your OTP for transaction is {otp}.
Valid for {settings.OTP_EXPIRY_MINUTES} mins.

Do not share this OTP with anyone. Bank NEVER calls or asks for your OTP.

Thanks from,

Federal bank
"""

    message = MIMEMultipart()

    message["From"] = settings.SMTP_FROM_EMAIL
    message["To"] = recipient_email
    message["Subject"] = subject

    message.attach(MIMEText(body, "plain"))

    try:
        if settings.SMTP_USE_SSL:
            with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                server.sendmail(settings.SMTP_FROM_EMAIL, recipient_email, message.as_string())
        else:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.ehlo()
                if settings.SMTP_USE_TLS:
                    server.starttls()
                    server.ehlo()
                server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                server.sendmail(settings.SMTP_FROM_EMAIL, recipient_email, message.as_string())
    except Exception as exc:
        return {
            "status": "failed",
            "recipient": recipient_email,
            "otp": otp,
            "reason": str(exc),
        }

    return {"status": "sent", "recipient": recipient_email, "otp": otp}