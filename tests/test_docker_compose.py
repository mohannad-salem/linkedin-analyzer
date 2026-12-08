from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def test_db_service_is_local_postgres_17_with_a_named_volume() -> None:
    compose = yaml.safe_load((ROOT / "docker-compose.yml").read_text())
    db = compose["services"]["db"]
    assert db["image"] == "postgres:17"
    assert db["environment"] == {
        "POSTGRES_USER": "app",
        "POSTGRES_PASSWORD": "app",
        "POSTGRES_DB": "app",
    }
    assert db["healthcheck"]["test"]
    # Data lives on a named volume declared at the top level, not a host folder.
    mounts = [v for v in db["volumes"] if v.endswith("/var/lib/postgresql/data")]
    assert len(mounts) == 1
    volume_name = mounts[0].split(":")[0]
    assert not volume_name.startswith((".", "/"))
    assert volume_name in compose["volumes"]
