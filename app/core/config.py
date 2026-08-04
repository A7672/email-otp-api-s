from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "Bank Email OTP API"

    DATABASE_SERVER: str
    DATABASE_PORT: int = 1433
    DATABASE_NAME: str
    DATABASE_USERNAME: str
    DATABASE_PASSWORD: str

    SMTP_HOST: str
    SMTP_PORT: int = 587
    SMTP_USERNAME: str
    SMTP_PASSWORD: str
    SMTP_FROM_EMAIL: str
    SMTP_USE_TLS: bool = True
    SMTP_USE_SSL: bool = False
    EMAIL_DEBUG: bool = False

    OTP_SESSION_MINUTES: int = 15
    OTP_EXPIRY_MINUTES: int = 5

    OTP_MAX_ATTEMPTS: int = 5
    OTP_MAX_RESENDS: int = 3

    OTP_RESEND_COOLDOWN_SECONDS: int = 60

    OTP_SECRET: str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()