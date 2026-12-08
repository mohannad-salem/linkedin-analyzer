from allauth.account.forms import RequestLoginCodeForm as BaseRequestLoginCodeForm

from accounts.services import get_or_create_user_for_allowed_email


class RequestLoginCodeForm(BaseRequestLoginCodeForm):
    """Only allowed emails get a code. Everyone else sees exactly the same result (D-031).

    The base form already hides unknown emails (ACCOUNT_PREVENT_ENUMERATION); this swaps
    "has an account" for "is on the allowed list".
    """

    def clean_email(self) -> str:
        email = super().clean_email()  # applies the rate limit
        if email:
            self._user = get_or_create_user_for_allowed_email(email)
        return email
