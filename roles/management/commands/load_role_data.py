from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandError, CommandParser

from roles.services import DEFAULT_DIR, RoleDataError, load_role_data


class Command(BaseCommand):
    help = "Load the role data files from role_data/ into the database. Safe to run again."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "--dir",
            default=str(DEFAULT_DIR),
            help="Folder holding stages.toml, thresholds.toml and roles/ (default: role_data/).",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        try:
            result = load_role_data(Path(options["dir"]))
        except RoleDataError as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(
            f"load_role_data: {result.created} created, {result.updated} updated, "
            f"{result.unchanged} unchanged, {result.removed} removed."
        )
