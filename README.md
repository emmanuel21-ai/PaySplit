# PaySplit

PaySplit is a salary allocation API built with FastAPI and PostgreSQL.

## Features
- JWT authentication and Argon2 password hashing
- Wallet and beneficiary management
- Encrypted beneficiary account numbers
- Fixed and percentage salary split rules
- Decimal-based salary split engine
- Double-entry ledger
- Salary account records
- Transaction history and receipts
- Transfer tracking
- KYC status and tier limits
- Audit logs
- Email notification service
- OpenAPI documentation

## Technology
Python, FastAPI, PostgreSQL, SQLAlchemy, Alembic, Pydantic, JWT, Fernet and HTTPX.

## Setup
1. Clone the repository.
2. Run python -m venv .venv.
3. Activate with .\.venv\Scripts\Activate.ps1.
4. Install dependencies with pip install -r requirements.txt.
5. Configure your .env file.
6. Run python -m alembic upgrade head.
7. Run uvicorn app.main:app --reload.

## Documentation
- Swagger: /docs
- ReDoc: /redoc
- OpenAPI: /openapi.json

## Security
Passwords are hashed and beneficiary account numbers are encrypted. Provider integrations must remain disabled until sandbox credentials and webhook verification are configured.

## Limitations
Dedicated provider-issued salary accounts, verified payout execution, production webhook verification and external KYC verification remain incomplete. KYC limits are illustrative.

## Testing
The salary split engine was tested with a NGN 10,000 salary, NGN 1,000 fixed allocation and 20% allocation. It returned NGN 3,000 allocated and NGN 7,000 remaining.

## Future Improvements
- Complete sandbox provider integration
- Scheduled split execution
- Automated integration tests
- Statement exports
- External KYC integration

## License
MIT
