# PaySplit — Technology Choices

## Project Overview
PaySplit is a salary allocation API designed to organise incoming salary funds into savings and planned destinations.

## Technology Stack
- Python — Main programming language.
- FastAPI — REST API framework.
- PostgreSQL — Relational database.
- SQLAlchemy — Database ORM.
- Alembic — Database migrations.
- Pydantic — Data validation.
- JWT — Authentication.
- Argon2 — Password hashing.
- APScheduler — Scheduled split processing.
- Pytest — Automated testing.

## Architecture
The application separates API routes, schemas, database models and business services for maintainability.

## Security
- Passwords are securely hashed.
- Protected endpoints require authentication.
- Beneficiary account information is encrypted.
- Environment variables hold configuration and secrets.
- The .env file must never be uploaded to GitHub.

## Sandbox Limitations
- Payment webhook verification is disabled pending verified provider integration.
- Live salary account provisioning is not implemented.
- External KYC verification is not connected.
- Actual payment-provider transfers are not enabled.
- Scheduled splits calculate allocations but do not move real funds.
- Email delivery requires SMTP configuration.

## Automated Tests
Seven automated tests passed in the latest recorded local test run.

## Running Locally
1. Activate the virtual environment.
2. Install requirements using pip install -r requirements.txt.
3. Configure environment variables in .env.
4. Apply migrations using python -m alembic upgrade head.
5. Start the API using python -m uvicorn app.main:app --reload.
6. Open http://127.0.0.1:8000/docs.
