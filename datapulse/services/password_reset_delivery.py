import os
import smtplib
import ssl
from datetime import UTC, datetime
from email.message import EmailMessage
from email.utils import formataddr
from html import escape
from pathlib import Path
from urllib.parse import urlencode

OUTBOX_PATH = (
    Path(__file__).resolve().parents[2]
    / "datapulse_storage"
    / "password_reset_outbox.txt"
)


def _build_reset_link(token: str) -> str:
    frontend_url = (
        os.getenv(
            "FRONTEND_BASE_URL",
            "http://127.0.0.1:5173",
        )
        .strip()
        .rstrip("/")
    )

    if not frontend_url.startswith(("http://", "https://")):
        raise ValueError("FRONTEND_BASE_URL must be a valid HTTP(S) URL.")

    query = urlencode({"token": token})
    return f"{frontend_url}/reset-password?{query}"


def _deliver_using_smtp(email: str, reset_link: str) -> None:
    smtp_username = os.getenv("SMTP_USERNAME", "").strip()
    smtp_password = "".join(os.getenv("SMTP_PASSWORD", "").split())

    if not smtp_username or not smtp_password:
        raise RuntimeError("SMTP_USERNAME and SMTP_PASSWORD must both be configured.")

    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    sender_name = os.getenv("SMTP_SENDER_NAME", "DataPulse AI").strip()
    sender_email = os.getenv("SMTP_FROM_EMAIL", smtp_username).strip()

    message = EmailMessage()
    message["Subject"] = "Reset your DataPulse AI password"
    message["From"] = formataddr((sender_name, sender_email))
    message["To"] = email
    message.set_content(
        "Hello,\n\n"
        "We received a request to reset your DataPulse AI password.\n\n"
        "Use the link below to choose a new password:\n"
        f"{reset_link}\n\n"
        "This link expires in 30 minutes and can only be used once.\n"
        "If you did not request this, you can safely ignore this email.\n\n"
        "Regards,\n"
        "DataPulse AI"
    )

    message.add_alternative(
        f"""
        <html>
          <body>
            <h2>Reset your DataPulse AI password</h2>
            <p>We received a request to reset your DataPulse AI password.</p>
            <p>
              <a href="{escape(reset_link, quote=True)}">
                Reset your password
              </a>
            </p>
            <p>This link expires in 30 minutes and can only be used once.</p>
            <p>
              If you did not request this, you can safely ignore this email.
            </p>
            <p>Regards,<br />DataPulse AI</p>
          </body>
        </html>
        """,
        subtype="html",
    )

    context = ssl.create_default_context()
    timeout = float(os.getenv("SMTP_TIMEOUT_SECONDS", "20"))

    with smtplib.SMTP(smtp_host, smtp_port, timeout=timeout) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(smtp_username, smtp_password)
        server.send_message(message)


def _write_to_local_outbox(email: str, reset_link: str) -> None:
    environment = os.getenv("APP_ENV", "development").strip().lower()

    if environment != "development":
        raise RuntimeError(
            "Local password-reset delivery is available only in development."
        )

    OUTBOX_PATH.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(UTC).isoformat()

    with OUTBOX_PATH.open("a", encoding="utf-8") as outbox:
        outbox.write(
            f"Timestamp: {timestamp}\n"
            f"Recipient: {email}\n"
            f"Password reset link: {reset_link}\n"
            f"{'-' * 72}\n"
        )


def deliver_password_reset_link(email: str, token: str) -> None:
    """Deliver a password-reset link through SMTP or the local dev outbox."""

    reset_link = _build_reset_link(token)

    smtp_username = os.getenv("SMTP_USERNAME", "").strip()
    smtp_password = os.getenv("SMTP_PASSWORD", "").strip()

    if smtp_username or smtp_password:
        _deliver_using_smtp(email, reset_link)
        return

    _write_to_local_outbox(email, reset_link)
