"""Email delivery helpers.

By default MAIL_ENABLED=False and reset links are printed to the console/log.
To use a real provider later:

  1. Set MAIL_ENABLED=True and the MAIL_* variables in .env
  2. Either install Flask-Mail (`pip install Flask-Mail`) — this module will
     use it automatically if it is initialized on the app — or keep the
     stdlib SMTP path below.

  EmailJS is a browser-side service; if you adopt it, call it from a template
  and keep this function as the server-side fallback.
"""

from __future__ import annotations

import logging
import smtplib
from email.message import EmailMessage

from flask import current_app

logger = logging.getLogger("ums.mail")


def send_email(to: str, subject: str, body: str) -> bool:
    """Send `body` to `to`. Returns True if a delivery attempt was made."""
    if current_app.config.get("MAIL_ENABLED"):
        if _send_with_flask_mail(to, subject, body):
            return True
        return _send_with_smtp(to, subject, body)

    _log_instead(to, subject, body)
    return True


def send_password_reset(user, reset_url: str) -> None:
    subject = "Reset your User Management password"
    body = (
        f"Hello {user.name},\n\n"
        "We received a request to reset your password. "
        "Open the link below (it expires after a limited time):\n\n"
        f"{reset_url}\n\n"
        "If you did not request this, you can ignore this message.\n"
    )
    send_email(user.email, subject, body)


def _log_instead(to: str, subject: str, body: str) -> None:
    banner = (
        "\n========== EMAIL NOT CONFIGURED ==========\n"
        f"To: {to}\n"
        f"Subject: {subject}\n"
        f"{body}\n"
        "==========================================\n"
    )
    print(banner)
    logger.warning("MAIL_ENABLED is False; printed reset email for %s", to)


def _send_with_flask_mail(to: str, subject: str, body: str) -> bool:
    mail = current_app.extensions.get("mail")
    if mail is None:
        return False
    try:
        from flask_mail import Message
    except ImportError:
        logger.info("Flask-Mail is not installed; falling back to SMTP.")
        return False
    msg = Message(
        subject=subject,
        recipients=[to],
        body=body,
        sender=current_app.config.get("MAIL_DEFAULT_SENDER"),
    )
    mail.send(msg)
    return True


def _send_with_smtp(to: str, subject: str, body: str) -> bool:
    cfg = current_app.config
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = cfg.get("MAIL_DEFAULT_SENDER")
    msg["To"] = to
    msg.set_content(body)

    if cfg.get("MAIL_USE_SSL"):
        smtp = smtplib.SMTP_SSL(cfg["MAIL_SERVER"], cfg["MAIL_PORT"])
    else:
        smtp = smtplib.SMTP(cfg["MAIL_SERVER"], cfg["MAIL_PORT"])
    try:
        if cfg.get("MAIL_USE_TLS"):
            smtp.starttls()
        username = cfg.get("MAIL_USERNAME")
        password = cfg.get("MAIL_PASSWORD")
        if username:
            smtp.login(username, password)
        smtp.send_message(msg)
    finally:
        smtp.quit()
    return True
