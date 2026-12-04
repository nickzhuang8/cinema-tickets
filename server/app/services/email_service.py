import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import Config
from app.logger import logger


def send_confirmation(ref, name, email, seats, total):
    if not Config.SMTP_USER or not Config.SMTP_PASSWORD:
        logger.info(f'EMAIL SKIP: ref={ref} to={email} seats={seats}')
        return

    body = f'''Hello {name},

Your booking is confirmed!

Reference: {ref}
Seats: {seats}
Total: ${total:.2f}

Present your reference at the entrance.
Arrive 15 minutes before showtime.

Enjoy the movie!'''

    msg = MIMEMultipart()
    msg['Subject'] = f'Booking Confirmed [{ref}]'
    msg['From'] = f'{Config.SMTP_FROM_NAME} <{Config.SMTP_USER}>'
    msg['To'] = email
    msg.attach(MIMEText(body, 'plain'))

    with smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT) as server:
        server.starttls()
        server.login(Config.SMTP_USER, Config.SMTP_PASSWORD)
        server.send_message(msg)

    logger.info(f'EMAIL SENT: ref={ref} to={email}')
