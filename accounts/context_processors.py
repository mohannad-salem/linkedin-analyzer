from django.conf import settings
from django.http import HttpRequest


def product_name(request: HttpRequest) -> dict[str, str]:
    return {"product_name": settings.PRODUCT_NAME}
