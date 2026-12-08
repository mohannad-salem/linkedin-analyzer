from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Load role data files from role_data/ into the database (stub: loader comes later)."

    def handle(self, *args: object, **options: object) -> None:
        self.stdout.write("load_role_data: not implemented yet, nothing loaded.")
