"""SMTP email alerts for failed ETL runs."""
from email.message import EmailMessage
import smtplib


def send_failure_alert(settings, run_id: str, errors: list[str], logger) -> bool:
    """Send one failure email when SMTP alerting is configured."""
    if not settings.alert_email_enabled:
        logger.info("Failure email alert disabled")
        return False
    if not settings.smtp_host or not settings.alert_email_to:
        logger.warning("Failure email alert not sent: SMTP_HOST and ALERT_EMAIL_TO are required")
        return False

    recipients = [address.strip() for address in settings.alert_email_to.split(",") if address.strip()]
    if not recipients:
        logger.warning("Failure email alert not sent: ALERT_EMAIL_TO is empty")
        return False

    message = EmailMessage()
    message["Subject"] = f"Raqwani ETL FAILED - {settings.division.division_name}"
    message["From"] = settings.smtp_from or settings.smtp_user or recipients[0]
    message["To"] = ", ".join(recipients)
    message.set_content(
        "Raqwani ETL reported a failed run.\n\n"
        f"Division: {settings.division.division_name}\n"
        f"Run ID: {run_id}\n"
        f"Log file: logs/{settings.division.log_filename}\n\n"
        "Failure details:\n"
        + "\n".join(f"- {error}" for error in errors)
    )

    try:
        smtp_class = smtplib.SMTP_SSL if settings.smtp_use_ssl else smtplib.SMTP
        with smtp_class(settings.smtp_host, settings.smtp_port, timeout=30) as smtp:
            smtp.ehlo()
            if settings.smtp_use_tls and not settings.smtp_use_ssl:
                smtp.starttls()
                smtp.ehlo()
            if settings.smtp_user:
                smtp.login(settings.smtp_user, settings.smtp_password)
            smtp.send_message(message)
        logger.info("Failure email alert sent to %s", ", ".join(recipients))
        return True
    except Exception:
        logger.exception("Failure email alert could not be sent")
        return False
