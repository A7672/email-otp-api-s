import base64

from fastapi import FastAPI
from fastapi.responses import Response

from app.api.otp import router as otp_router

app = FastAPI(
    title="Bank Email OTP API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(otp_router)

FAVICON_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGMAAgADAAQABQ0ARwAAAAAElFTkSuQmCC=="
)


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(content=FAVICON_PNG, media_type="image/png")


@app.get("/")
def home():
    return {"message": "Hello from Python FastAPI"}


@app.get("/users")
def get_users():
    return {
        "users": [
            {"id": 1, "name": "Anil"},
            {"id": 2, "name": "Rahul"},
        ]
    }
