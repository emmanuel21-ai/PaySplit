from fastapi import FastAPI

from app.core.config import settings
from app.database.session import SessionLocal
from apscheduler.schedulers.background import BackgroundScheduler
from contextlib import asynccontextmanager
from app.services.scheduled_split_service import process_due_scheduled_splits
from app.api.scheduled_splits import router as scheduled_splits_router
from app.api.auth import router as auth_router
from app.api.wallet import router as wallet_router
from app.api.beneficiaries import router as beneficiaries_router
from app.api.split_rules import router as split_rules_router
from app.api.payments import router as payments_router
from app.api.transactions import router as transactions_router
from app.api.transfers import router as transfers_router
from app.api.kyc import router as kyc_router
from app.api.salary_accounts import router as salary_accounts_router
from app.api.payscribe_webhooks import router as payscribe_webhooks_router
from app.api.audit_logs import router as audit_logs_router

app = FastAPI(
    title=settings.APP_NAME,
    description="PaySplit salary allocation and financial management API.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(wallet_router, prefix=settings.API_V1_PREFIX)
app.include_router(beneficiaries_router, prefix=settings.API_V1_PREFIX)
app.include_router(split_rules_router, prefix=settings.API_V1_PREFIX)
app.include_router(payments_router, prefix=settings.API_V1_PREFIX)
app.include_router(transactions_router, prefix=settings.API_V1_PREFIX)
app.include_router(transfers_router, prefix=settings.API_V1_PREFIX)
app.include_router(kyc_router, prefix=settings.API_V1_PREFIX)
app.include_router(salary_accounts_router, prefix=settings.API_V1_PREFIX)
app.include_router(payscribe_webhooks_router, prefix=settings.API_V1_PREFIX)
app.include_router(audit_logs_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "application": "PaySplit",
    }

app.include_router(scheduled_splits_router, prefix=settings.API_V1_PREFIX)
