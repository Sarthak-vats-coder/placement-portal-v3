from smtplib import SMTP
from email.mime.text import MIMEText

from config import Config


def send_email(to_email, subject, body):
    msg = MIMEText(body, "html")
    msg["Subject"] = subject
    msg["From"] = Config.FROM_EMAIL
    msg["To"] = to_email

    with SMTP(Config.SMT_host, Config.SMT_port, timeout=10) as server:
        if Config.SMTP_STARTTLS:
            server.starttls()
        if Config.SMTP_USERNAME:
            server.login(Config.SMTP_USERNAME, Config.SMTP_PASSWORD or "")
        server.sendmail(Config.FROM_EMAIL, [to_email], msg.as_string())
