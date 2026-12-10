
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "PaySplit"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str
    SECRET_KEY: str

    HEPAID_SECRET_KEY: str = ""

    PAYSCRIBE_API_KEY: str = ""
    PAYSCRIBE_SIGNING_SECRET: str = ""
    PAYSCRIBE_WEBHOOK_SECRET: str = ""
    PAYSCRIBE_ENABLED: bool = False
    PAYMENT_WEBHOOK_ENABLED: bool = False

    DOJAH_APP_ID: str = ""
    DOJAH_SECRET: str = ""

    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

