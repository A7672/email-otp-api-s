from urllib.parse import quote_plus

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


connection_string = (
    f"DRIVER={{ODBC Driver 18 for SQL Server}};"
    f"SERVER={settings.DATABASE_SERVER},{settings.DATABASE_PORT};"
    f"DATABASE={settings.DATABASE_NAME};"
    f"UID={settings.DATABASE_USERNAME};"
    f"PWD={settings.DATABASE_PASSWORD};"
    f"TrustServerCertificate=yes;"
)


DATABASE_URL = (
    "mssql+pyodbc:///?odbc_connect="
    + quote_plus(connection_string)
)


try:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
    )
    SessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )
except Exception:  # pragma: no cover - allows docs/import to work without DB driver
    engine = None
    SessionLocal = None


class Base(DeclarativeBase):
    pass


def get_db():
    if SessionLocal is None:
        raise RuntimeError("Database is not configured for this environment")

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()