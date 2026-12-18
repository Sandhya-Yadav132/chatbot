
import os
import smtplib

from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def send_registration_email(to_email: str, name: str):

    message = EmailMessage()

    message["Subject"] = "Registration Successful!"
    message["From"] = os.getenv("EMAIL_FROM")
    message["To"] = to_email

    message.set_content(f"""
Hello {name},

You have successfully registered with our Chatbot application.

Thank you for joining us!

Regards,
Chatbot Team
    """)

    with smtplib.SMTP(
        os.getenv("SMTP_HOST"),
        int(os.getenv("SMTP_PORT"))
    ) as server:

        server.starttls()

        server.login(
            os.getenv("SMTP_USERNAME"),
            os.getenv("SMTP_PASSWORD")
        )

        server.send_message(message)

    return True


def send_otp_email(to_email: str, name: str, otp: str):

    message = EmailMessage()

    message["Subject"] = "Your Login Verification OTP"
    message["From"] = os.getenv("EMAIL_FROM")
    message["To"] = to_email

    message.set_content(f"""
Hello {name},

Your login verification OTP is: {otp}

This OTP is valid for 2 minutes.

Please do not share this OTP with anyone.

If you did not attempt to log in, please ignore this email.

Regards,
Chatbot Team
    """)

    with smtplib.SMTP(
        os.getenv("SMTP_HOST"),
        int(os.getenv("SMTP_PORT"))
    ) as server:

        server.starttls()

        server.login(
            os.getenv("SMTP_USERNAME"),
            os.getenv("SMTP_PASSWORD")
        )

        server.send_message(message)

    return True
