import smtplib
from email.mime.text import MIMEText


def is_mail_configured(config) -> bool:
    return bool(config.get("MAIL_SERVER") and config.get("MAIL_USERNAME") and config.get("MAIL_PASSWORD"))


def send_password_reset_email(config, to_email: str, reset_url: str) -> bool:
    """Returns True if the email was sent, False if mail isn't configured or
    sending failed - callers should have a dev-mode fallback either way."""
    if not is_mail_configured(config):
        return False

    body = (
        "Hi,\n\n"
        "We received a request to reset your RoleLens password. "
        "Click the link below to choose a new one - it expires in 30 minutes.\n\n"
        f"{reset_url}\n\n"
        "If you didn't request this, you can safely ignore this email."
    )
    msg = MIMEText(body)
    msg["Subject"] = "Reset your RoleLens password"
    msg["From"] = config["MAIL_FROM"]
    msg["To"] = to_email

    try:
        with smtplib.SMTP(config["MAIL_SERVER"], config["MAIL_PORT"], timeout=10) as server:
            server.starttls()
            server.login(config["MAIL_USERNAME"], config["MAIL_PASSWORD"])
            server.sendmail(config["MAIL_FROM"], [to_email], msg.as_string())
        return True
    except Exception:
        return False
