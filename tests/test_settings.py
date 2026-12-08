import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from django.apps import apps
from django.conf import settings

ROOT = Path(__file__).resolve().parent.parent
SENTINEL = "sentinel-value-must-never-be-printed"


def load_settings(env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    """Import the settings module in a clean process with only the given variables."""
    clean = {"PATH": os.environ["PATH"], "ENV_FILE": str(ROOT / "no-such-env-file")}
    return subprocess.run(
        [sys.executable, "-c", "import config.settings"],
        cwd=ROOT,
        env={**clean, **env},
        capture_output=True,
        text=True,
    )


def test_production_refuses_to_start_naming_the_missing_variable_only() -> None:
    result = load_settings(
        {
            "DJANGO_ENV": "production",
            "DJANGO_SECRET_KEY": SENTINEL,
            "ALLOWED_HOSTS": SENTINEL,
            "ANTHROPIC_API_KEY": SENTINEL,
            "ANTHROPIC_MODEL": SENTINEL,
            "RESEND_API_KEY": SENTINEL,
            # DATABASE_URL is missing
        }
    )
    assert result.returncode != 0
    assert "DATABASE_URL" in result.stderr
    assert SENTINEL not in result.stderr + result.stdout


@pytest.mark.parametrize("mode", [None, "prod", "staging", ""])
def test_missing_or_unknown_mode_is_treated_as_production(mode: str | None) -> None:
    env = {} if mode is None else {"DJANGO_ENV": mode}
    result = load_settings(env)
    assert result.returncode != 0
    assert "DJANGO_SECRET_KEY" in result.stderr


def test_production_starts_when_everything_is_set() -> None:
    result = load_settings(
        {
            "DJANGO_ENV": "production",
            "DJANGO_SECRET_KEY": "x",
            "DATABASE_URL": "postgres://u:p@localhost:5432/d",
            "ALLOWED_HOSTS": "example.com",
            "ANTHROPIC_API_KEY": "x",
            "ANTHROPIC_MODEL": "m",
            "RESEND_API_KEY": "x",
        }
    )
    assert result.returncode == 0, result.stderr


def test_development_and_test_do_not_need_secrets() -> None:
    for mode in ("development", "test"):
        assert load_settings({"DJANGO_ENV": mode}).returncode == 0


def test_project_apps_are_registered() -> None:
    for label in ("accounts", "roles", "bank", "ai"):
        assert apps.is_installed(label)


def test_django_q2_uses_the_orm_broker() -> None:
    assert settings.Q_CLUSTER["orm"] == "default"
    assert apps.is_installed("django_q")
    # D-051: never re-run a job by itself; stop it at 5 minutes.
    assert settings.Q_CLUSTER["max_attempts"] == 1
    assert settings.Q_CLUSTER["timeout"] == 300


def test_render_blueprint() -> None:
    blueprint = yaml.safe_load((ROOT / "render.yaml").read_text())
    services = {s["type"]: s for s in blueprint["services"]}
    database_names = {d["name"] for d in blueprint["databases"]}
    assert set(services) == {"web", "worker"}
    assert services["web"]["healthCheckPath"] == "/health/"
    assert blueprint["databases"]
    for item in [*blueprint["services"], *blueprint["databases"]]:
        assert item["region"] == "ohio"
    for service in services.values():
        env_vars = {v["key"]: v for v in service["envVars"]}
        assert env_vars["DJANGO_ENV"]["value"] == "production"
        for secret in (
            "DJANGO_SECRET_KEY",
            "ANTHROPIC_API_KEY",
            "RESEND_API_KEY",
            "ALLOWED_HOSTS",
        ):
            assert env_vars[secret] == {"key": secret, "sync": False}
        assert env_vars["DATABASE_URL"]["fromDatabase"]["name"] in database_names
        assert env_vars["DATABASE_URL"]["fromDatabase"]["property"] == "connectionString"

    # D-049: every deploy runs these three, in this order, before the new version starts.
    steps = [s.strip() for s in services["web"]["preDeployCommand"].split("&&")]
    assert [s.rsplit(" ", 1)[-1] for s in steps] == [
        "--noinput",
        "load_role_data",
        "load_consent_versions",
    ]
    assert "manage.py migrate" in steps[0]


def test_stub_commands_exist() -> None:
    from django.core.management import call_command

    call_command("load_role_data")
    call_command("load_consent_versions")
