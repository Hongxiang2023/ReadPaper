from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage


def send(subject: str, html: str, configured_recipient: str = "") -> bool:
    host = os.environ.get("SMTP_HOST")
    recipient = os.environ.get("DIGEST_TO") or configured_recipient
    sender = os.environ.get("DIGEST_FROM")
    if not (host and recipient and sender):
        return False
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = recipient
    message.set_content("Your email client does not support this HTML digest.")
    message.add_alternative(html, subtype="html")
    port = int(os.environ.get("SMTP_PORT", "587"))
    with smtplib.SMTP(host, port, timeout=30) as client:
        if os.environ.get("SMTP_TLS", "true").lower() == "true":
            client.starttls()
        username = os.environ.get("SMTP_USERNAME")
        password = os.environ.get("SMTP_PASSWORD")
        if username and password:
            # Google displays app passwords in four-character groups. Secrets
            # copied from that screen may retain spaces or line breaks.
            client.login(username, "".join(password.split()))
        client.send_message(message)
    return True
