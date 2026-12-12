"""Initial API foundation. Production authentication and persistence are release blockers."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings, SettingsConfigDict
from app.accounting import JournalEntryInput


class Settings(BaseSettings):
    app_env: str = "development"
    cors_origins: str = "http://localhost:3000"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
app = FastAPI(
    title="GTT Accounting API",
    description="Bilingual, multi-company accounting platform API foundation.",
    version="0.1.0",
    docs_url="/docs" if settings.app_env != "production" else None,
    redoc_url=None,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/health", tags=["Operations"])
def health():
    return {"status": "ok", "service": "gtt-accounting-api", "version": "0.1.0"}


@app.post("/v1/accounting/validate-entry", tags=["Accounting"])
def validate_entry(entry: JournalEntryInput):
    """Validate a draft entry only; this endpoint does not persist or post it."""
    debit_total = sum((line.debit for line in entry.lines), start=0)
    credit_total = sum((line.credit for line in entry.lines), start=0)
    return {
        "valid": True,
        "status": "draft_validated",
        "currency": entry.currency,
        "total_debit": str(debit_total),
        "total_credit": str(credit_total),
        "message": "Balanced draft. No ledger posting has occurred.",
    }
