import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def ignored(path: str) -> bool:
    return subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT).returncode == 0


@pytest.mark.parametrize(
    "path",
    [".env", ".env.local", "uploads/a.bin", "data/x.json", "profile.pdf", "docs/x.pdf"],
)
def test_private_files_are_ignored(path: str) -> None:
    assert ignored(path)


def test_fake_fixtures_and_env_example_are_not_ignored() -> None:
    assert not ignored("tests/fixtures/fake/fake-profile.pdf")
    assert not ignored(".env.example")
