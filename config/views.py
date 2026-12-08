from django.http import HttpRequest, HttpResponse
from django.views.decorators.http import require_GET


@require_GET
def health(request: HttpRequest) -> HttpResponse:
    """Answers 200 without signing in. CI and Render's health check use it."""
    return HttpResponse("ok", content_type="text/plain")
