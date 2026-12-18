
import os
import smtplib

from email.message import EmailMessage
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def send_registration_email(to_email: str, name: str):

    # Create email object
    message = EmailMessage()

    # Email headers
    message["Subject"] = "Registration Successful!"
    message["From"] = os.getenv("EMAIL_FROM")
    message["To"] = to_email

    # Email body
    message.set_content(f"""
Hello {name},

You have successfully registered with our Chatbot application.

Thank you for joining us!

Regards,
Chatbot Team
    """)

    # Connect to SMTP server
    with smtplib.SMTP(
        os.getenv("SMTP_HOST"),
        int(os.getenv("SMTP_PORT"))
    ) as server:

        # Secure the connection
        server.starttls()

        # Authenticate sender
        server.login(
            os.getenv("SMTP_USERNAME"),
            os.getenv("SMTP_PASSWORD")
        )

        # Send email
        server.send_message(message)

    return True
