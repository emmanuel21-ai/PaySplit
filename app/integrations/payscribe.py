import hashlib
import hmac
import json
import secrets
import time

import httpx

from app.core.config import settings


SANDBOX_BASE_URL = "https://sandbox.payscribe.ng"


class PayscribeError(Exception):
    pass


class PayscribeClient:
    def __init__(self):
        if not settings.PAYSCRIBE_ENABLED:
            raise PayscribeError("Payscribe integration is disabled.")

        if not settings.PAYSCRIBE_API_KEY:
            raise PayscribeError("Payscribe API key is missing.")

        self.api_key = settings.PAYSCRIBE_API_KEY
        self.signing_secret = settings.PAYSCRIBE_SIGNING_SECRET

    def request(self, method: str, path: str, data=None):
        if not path.startswith("/api/v1/"):
            raise PayscribeError("Invalid Payscribe API path.")

        body = "" if data is None else json.dumps(
            data, separators=(",", ":"), default=str
        )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        if self.signing_secret:
            timestamp = str(int(time.time()))
            nonce = secrets.token_hex(16)
            body_hash = hashlib.sha256(body.encode()).hexdigest()

            message = "\n".join([
                timestamp,
                nonce,
                method.upper(),
                path,
                body_hash,
            ])

            signature = hmac.new(
                self.signing_secret.encode(),
                message.encode(),
                hashlib.sha256,
            ).hexdigest()

            headers.update({
                "X-Payscribe-Timestamp": timestamp,
                "X-Payscribe-Nonce": nonce,
                "X-Payscribe-Signature": signature,
            })

        try:
            response = httpx.request(
                method=method.upper(),
                url=f"{SANDBOX_BASE_URL}{path}",
                headers=headers,
                content=body.encode() if body else None,
                timeout=30,
            )

            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as exc:
            raise PayscribeError(
                f"Payscribe returned HTTP {exc.response.status_code}."
            ) from exc

        except (httpx.RequestError, ValueError) as exc:
            raise PayscribeError(
                "Could not complete the Payscribe request."
            ) from exc

    def get_business_profile(self):
        return self.request("GET", "/api/v1/my-account/profile")

    def get_account_balances(self):
        return self.request("GET", "/api/v1/my-account/balances")
