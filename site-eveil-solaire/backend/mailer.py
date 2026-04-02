from email.message import EmailMessage
import os
import smtplib
from datetime import datetime, timezone
import logging

SMTP_HOST = "127.0.0.1"
SMTP_PORT = 25
MAIL_TRANSPORT = os.environ.get("MAIL_TRANSPORT", "smtp").strip().lower() or "smtp"

CONTACT_MAIL_FROM = "eveil-solaire-backend@guilhaume.fr"
CONTACT_MAIL_TO = "eveil-solaire-contact-form@guilhaume.fr"
CONTACT_MAIL_SUBJECT = "[Éveil Solaire] Nouveau message de contact"
ALERT_MAIL_TO = "eveil-solaire-alert@guilhaume.fr"
ALERT_MAIL_SUBJECT = "[Éveil Solaire][Alerte] Événement backend formulaire"

logger = logging.getLogger("eveil_solaire.mailer")


def build_contact_email(*, nom, email, message, ip_source, user_agent):
    sent_at = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")

    body = "\n".join(
        [
            "Nouveau message reçu depuis le formulaire de contact.",
            "",
            f"Nom : {nom}",
            f"E-mail : {email}",
            f"IP source : {ip_source}",
            f"User-Agent : {user_agent}",
            f"Date serveur : {sent_at}",
            "",
            "Message :",
            message,
        ]
    )

    msg = EmailMessage()
    msg["Subject"] = CONTACT_MAIL_SUBJECT
    msg["From"] = CONTACT_MAIL_FROM
    msg["To"] = CONTACT_MAIL_TO
    msg["Reply-To"] = email
    msg.set_content(body)
    return msg


def send_contact_email(*, nom, email, message, ip_source, user_agent):
    msg = build_contact_email(
        nom=nom,
        email=email,
        message=message,
        ip_source=ip_source,
        user_agent=user_agent,
    )

    if MAIL_TRANSPORT == "console":
        logger.debug("mail_transport=console to=%s reply_to=%s", CONTACT_MAIL_TO, email)
        print("\n=== CONTACT FORM EMAIL (console transport) ===")
        print(msg.as_string())
        print("=== END CONTACT FORM EMAIL ===\n")
        return

    if MAIL_TRANSPORT != "smtp":
        logger.error("mail_transport_invalid value=%s", MAIL_TRANSPORT)
        raise ValueError(f"MAIL_TRANSPORT inconnu: {MAIL_TRANSPORT}")

    logger.debug("mail_transport=smtp host=%s port=%s to=%s reply_to=%s", SMTP_HOST, SMTP_PORT, CONTACT_MAIL_TO, email)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as smtp:
        smtp.send_message(msg)


def send_alert_email(*, subject, message):
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = CONTACT_MAIL_FROM
    msg["To"] = ALERT_MAIL_TO
    msg.set_content(message)

    if MAIL_TRANSPORT == "console":
        logger.debug("alert_transport=console to=%s", ALERT_MAIL_TO)
        print("\n=== BACKEND ALERT EMAIL (console transport) ===")
        print(msg.as_string())
        print("=== END BACKEND ALERT EMAIL ===\n")
        return

    if MAIL_TRANSPORT != "smtp":
        logger.error("alert_transport_invalid value=%s", MAIL_TRANSPORT)
        raise ValueError(f"MAIL_TRANSPORT inconnu: {MAIL_TRANSPORT}")

    logger.debug("alert_transport=smtp host=%s port=%s to=%s", SMTP_HOST, SMTP_PORT, ALERT_MAIL_TO)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as smtp:
        smtp.send_message(msg)