from __future__ import annotations

import secrets

from django.conf import settings
from django.core.mail import send_mail

from .models import SearchHistory


def generate_numeric_code(length: int = 6) -> str:
    # Cryptographically secure numeric code.
    upper = 10 ** length
    return str(secrets.randbelow(upper)).zfill(length)


def send_code_email(*, to_email: str, subject: str, code: str) -> None:
    message = f"Your verification/reset code is: {code}"
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[to_email],
        fail_silently=True,
    )


def record_search_history(*, user, search_type: str, query: str) -> None:
    clean_query = (query or "").strip()
    if not clean_query:
        return
    SearchHistory.objects.create(user=user, search_type=search_type, query=clean_query)

