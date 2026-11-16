"""
Actual email sending - only call this after a human has reviewed and
approved the draft. Never wire this to run automatically.
"""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict
import config


def send_email(draft: Dict, resume_path: str) -> bool:
    msg = MIMEMultipart()
    msg['From'] = config.SMTP_EMAIL
    msg['To'] = draft['to']
    msg['Subject'] = draft['subject']
    msg.attach(MIMEText(draft['body'], 'plain'))

    with open(resume_path, 'rb') as f:
        part = MIMEBase('application', 'octet-stream')
        part.set_payload(f.read())
        encoders.encode_base64(part)
        # Using os.path.basename ensures it works on both Windows (\) and Unix (/) paths
        import os
        filename = os.path.basename(resume_path)
        part.add_header('Content-Disposition', f'attachment; filename="{filename}"')
        msg.attach(part)

    try:
        server = smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT)
        server.starttls()
        server.login(config.SMTP_EMAIL, config.SMTP_APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"[EmailSender] Failed to send: {e}")
        return False
