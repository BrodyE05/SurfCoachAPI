# app/auth/emails.py
# Sending email. The rest of the app calls one function per kind of email and
# never cares how it is delivered.
#
# EMAIL_BACKEND picks the delivery:
#   console (the default)  prints the email in the terminal running the API.
#                          For development: no account or domain needed.
# A real provider is added here later as another EMAIL_BACKEND value.

import os


def send_password_reset_email(to: str, name: str, code: str, minutes: int) -> None:
    body = (
        f"Hi {name},\n\n"
        f"Your SurfCoach password reset code is: {code}\n\n"
        f"It expires in {minutes} minutes. If you did not ask to reset your "
        f"password, you can ignore this email.\n"
    )
    _deliver(to, "Your SurfCoach password reset code", body)


def _deliver(to: str, subject: str, body: str) -> None:
    backend = os.getenv("EMAIL_BACKEND", "console")

    if backend == "console":
        print(
            "\n--- email (EMAIL_BACKEND=console) ---\n"
            f"To: {to}\nSubject: {subject}\n\n{body}"
            "-------------------------------------\n",
            flush=True,
        )
        return

    raise RuntimeError(f"Unknown EMAIL_BACKEND: {backend!r}")