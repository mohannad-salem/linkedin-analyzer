from typing import Any

from allauth.account.adapter import DefaultAccountAdapter
from django.conf import settings
from django.http import HttpRequest


class AccountAdapter(DefaultAccountAdapter):
    def is_open_for_signup(self, request: HttpRequest) -> bool:
        # Nobody signs themselves up: accounts appear only for allowed emails (D-013).
        return False

    def send_mail(self, template_prefix: str, email: str, context: dict[str, Any]) -> None:
        # Emails use the placeholder name from settings, never a typed-in name (D-048).
        context = {**context, "product_name": settings.PRODUCT_NAME}
        super().send_mail(template_prefix, email, context)
