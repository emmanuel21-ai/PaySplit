
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import settings
from app.database.session import SessionLocal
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


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler(timezone="UTC")


def run_scheduled_splits():
    try:
        with SessionLocal() as db:
            processed = process_due_scheduled_splits(db)

        if processed:
            logger.info("Processed %s scheduled splits.", processed)

    except Exception:
        logger.exception("Scheduled split processing failed.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.add_job(
        run_scheduled_splits,
        trigger="interval",
        seconds=30,
        id="process_due_scheduled_splits",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=60,
    )

    scheduler.start()
    logger.info("PaySplit scheduled split worker started.")

    try:
        yield
    finally:
        if scheduler.running:
            scheduler.shutdown(wait=False)
            logger.info("PaySplit scheduled split worker stopped.")


app = FastAPI(
    title=settings.APP_NAME,
    description="PaySplit salary allocation and financial management API.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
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
app.include_router(scheduled_splits_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "application": "PaySplit",
    }
