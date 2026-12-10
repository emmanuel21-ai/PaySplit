import hashlib
import hmac
import time

from app.core.config import settings


class PayscribeWebhookError(Exception):
    pass


def verify_payscribe_webhook(
    raw_body: bytes,
    event_id: str,
    timestamp: str,
    signature: str,
) -> bool:
    secret = settings.PAYSCRIBE_WEBHOOK_SECRET

    if not secret:
        raise PayscribeWebhookError(
            "Payscribe webhook secret is not configured."
        )

    if not event_id or not timestamp or not signature:
        raise PayscribeWebhookError("Missing webhook security headers.")

    try:
        event_time = int(timestamp)
    except ValueError as exc:
        raise PayscribeWebhookError("Invalid webhook timestamp.") from exc

    if abs(int(time.time()) - event_time) > 300:
        raise PayscribeWebhookError("Webhook timestamp has expired.")

    if not signature.startswith("v1="):
        raise PayscribeWebhookError("Invalid webhook signature format.")

    message = (
        timestamp.encode()
        + b"."
        + event_id.encode()
        + b"."
        + raw_body
    )

    expected = "v1=" + hmac.new(
        secret.encode(),
        message,
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(expected, signature):
        raise PayscribeWebhookError("Webhook signature verification failed.")

    return True
