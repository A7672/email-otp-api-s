from pydantic import BaseModel, EmailStr, Field


class SendOtpRequest(BaseModel):
    email: EmailStr = Field(
        example="user@example.com",
        description="Email address where the OTP should be sent",
    )


class VerifyOtpRequest(BaseModel):
    session_id: str = Field(example="12345678-1234-1234-1234-123456789abc")
    otp: str = Field(
        min_length=6,
        max_length=6,
        pattern=r"^\d{6}$",
        example="352794",
    )


class ResendOtpRequest(BaseModel):
    session_id: str = Field(example="12345678-1234-1234-1234-123456789abc")