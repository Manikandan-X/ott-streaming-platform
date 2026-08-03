import os
import smtplib

from email.message import EmailMessage

from app.core.config import settings


class EmailSender:

    def send_email(
        self,
        receiver_email: str,
        subject: str,
        body: str,
        attachments: list[str] | None = None,
    ):

        message = EmailMessage()

        message["Subject"] = subject
        message["From"] = settings.smtp_email
        message["To"] = receiver_email

        message.set_content(
            body,
        )

        if attachments:

            for file_path in attachments:

                with open(
                    file_path,
                    "rb",
                ) as file:

                    message.add_attachment(
                        file.read(),
                        maintype="application",
                        subtype="octet-stream",
                        filename=os.path.basename(file_path),
                    )

        with smtplib.SMTP(
            settings.smtp_host,
            settings.smtp_port,
        ) as smtp:

            smtp.starttls()

            smtp.login(
                settings.smtp_email,
                settings.smtp_password,
            )

            smtp.send_message(
                message,
            )


email_sender = EmailSender()