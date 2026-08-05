# ============================================================
#  Celery tasks for the users context (email delivery).
#
#  Tasks are pure side-effects: they only know about email + URL
#  strings and never touch business logic. During tests Celery runs
#  in eager mode (CELERY_TASK_ALWAYS_EAGER) and emails are captured
#  by Django's locmem backend.
# ============================================================

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


@shared_task
def send_password_reset_email(*, email: str, reset_url: str) -> None:
    """Send the password reset email containing a single-use reset link."""
    send_mail(
        subject="Password reset requested",
        message=(
            "We received a request to reset your password.\n\n"
            f"Follow this link to set a new password: {reset_url}\n\n"
            "If you did not request this, you can safely ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
    )


@shared_task
def send_verification_email(*, email: str, verify_url: str) -> None:
    """Send the email verification link for a newly created account."""
    send_mail(
        subject="Verify your email address",
        message=(
            "Welcome! Please confirm this is your email address.\n\n"
            f"Follow this link to verify your email: {verify_url}\n\n"
            "If you did not create an account, you can safely ignore "
            "this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
    )
