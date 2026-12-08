from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Load consent versions from docs/consent/ into the database (stub: loader comes later)."

    def handle(self, *args: object, **options: object) -> None:
        self.stdout.write("load_consent_versions: not implemented yet, nothing loaded.")
