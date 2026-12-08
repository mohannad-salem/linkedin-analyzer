from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import models
from django.db.models.functions import Lower


def normalize_email(value: str) -> str:
    return value.strip().lower()


class AllowedEmail(models.Model):
    """An email address that may sign in (D-013). Only these get a sign-in code (D-031)."""

    email = models.EmailField(unique=True)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["email"]
        constraints = [
            models.UniqueConstraint(Lower("email"), name="accounts_allowedemail_email_ci_unique"),
        ]

    def __str__(self) -> str:
        return self.email

    def save(self, *args: object, **kwargs: object) -> None:
        self.email = normalize_email(self.email)
        super().save(*args, **kwargs)  # type: ignore[arg-type]

    def clean(self) -> None:
        self.email = normalize_email(self.email)
        validate_email(self.email)
        clash = AllowedEmail.objects.filter(email__iexact=self.email).exclude(pk=self.pk)
        if clash.exists():
            raise ValidationError({"email": "This email is already on the allowed list."})
