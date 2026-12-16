import os
import smtplib
from email.message import EmailMessage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(BASE_DIR, ".env")


def _load_env_file():
    # Read simple KEY=VALUE lines without requiring an extra package.
    if not os.path.exists(ENV_FILE):
        return
    with open(ENV_FILE, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def send_match_email(lost_item, found_item, similarity, match_id):
    _load_env_file()
    sender = os.getenv("GMAIL_ADDRESS", "").strip()
    app_password = os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "")
    recipient = lost_item.get("email", "").strip()

    if not sender or not app_password:
        return False, "Email is not configured. Add Gmail credentials to .env."
    if not recipient:
        return False, "Lost person's email address is missing."

    message = EmailMessage()
    message["Subject"] = "Possible match for your lost item"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        f"""Hello,

A possible match has been found for the item you reported as lost.

Lost item: {lost_item.get('name', '')}
Found item: {found_item.get('name', '')}
Overall similarity: {similarity}%
Match reference: {match_id}

Please contact the campus Lost and Found team to verify the item.
The similarity score is an automated estimate, not proof that this is your item.

Regards,
Campus Lost and Found Team
"""
    )

    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(sender, app_password)
            server.send_message(message)
        return True, "Email sent successfully."
    except Exception as error:
        return False, str(error)
