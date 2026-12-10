import smtplib
from email.message import EmailMessage

from app.core.config import settings


class EmailNotificationError(Exception):
    pass


def send_email(to_email: str, subject: str, body: str) -> bool:
    if not all([
        settings.SMTP_HOST,
        settings.SMTP_USERNAME,
        settings.SMTP_PASSWORD,
        settings.SMTP_FROM_EMAIL,
    ]):
        return False

    message = EmailMessage()
    message["From"] = settings.SMTP_FROM_EMAIL
    message["To"] = to_email
    message["Subject"] = subject
    message.set_content(body)

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=20) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(message)

        return True

    except (smtplib.SMTPException, OSError) as exc:
        raise EmailNotificationError("Email notification could not be sent.") from exc


def send_salary_received_email(to_email: str, amount: str, currency: str = "NGN"):
    return send_email(
        to_email,
        "PaySplit - Salary Received",
        f"Your salary payment of {amount} {currency} has been received and recorded in PaySplit."
    )


def send_split_notification(to_email: str, amount: str, destination: str):
    return send_email(
        to_email,
        "PaySplit - Split Processed",
        f"Your allocation of {amount} NGN for {destination} has been recorded."
    )


def send_transfer_status_email(
    to_email: str,
    amount: str,
    status: str,
    reference: str,
):
    return send_email(
        to_email,
        "PaySplit - Transfer Status Update",
        f"Your transfer of {amount} NGN has a status of {status}.\nReference: {reference}"
    )
