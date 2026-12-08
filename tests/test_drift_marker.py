import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parent.parent


def load_root_conftest() -> ModuleType:
    spec = importlib.util.spec_from_file_location("root_conftest", ROOT / "conftest.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeItem:
    def __init__(self, *, drift: bool) -> None:
        self.keywords = {"drift": True} if drift else {}
        self.markers: list[pytest.MarkDecorator] = []

    def add_marker(self, marker: pytest.MarkDecorator) -> None:
        self.markers.append(marker)


def run_hook(items: list[FakeItem], config: pytest.Config) -> None:
    hook = load_root_conftest().pytest_collection_modifyitems
    hook(config, items)


def test_drift_tests_are_skipped_without_a_key(
    monkeypatch: pytest.MonkeyPatch, pytestconfig: pytest.Config
) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    drift, normal = FakeItem(drift=True), FakeItem(drift=False)
    run_hook([drift, normal], pytestconfig)
    assert [m.name for m in drift.markers] == ["skip"]
    assert normal.markers == []


def test_drift_tests_run_when_a_key_is_set(
    monkeypatch: pytest.MonkeyPatch, pytestconfig: pytest.Config
) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "made-up-key-for-this-test")
    drift = FakeItem(drift=True)
    run_hook([drift], pytestconfig)
    assert drift.markers == []


def test_marker_is_registered_and_default_run_deselects_drift() -> None:
    """The real pytest command line: default skips drift, -m drift selects it."""
    import os
    import subprocess
    import sys
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "test_sample.py").write_text(
            "import pytest\n\n@pytest.mark.drift\ndef test_d():\n    pass\n\n"
            "def test_n():\n    pass\n"
        )
        base = [
            sys.executable,
            "-m",
            "pytest",
            "--rootdir",
            str(ROOT),
            "-c",
            str(ROOT / "pyproject.toml"),
            "--strict-markers",
            "-p",
            "no:cacheprovider",
            "--collect-only",
            "-q",
            tmp,
        ]
        env = {**os.environ, "ANTHROPIC_API_KEY": "made-up"}
        default = subprocess.run(base, capture_output=True, text=True, env=env, cwd=ROOT)
        only_drift = subprocess.run(
            [*base, "-m", "drift"], capture_output=True, text=True, env=env, cwd=ROOT
        )
    assert "test_n" in default.stdout and "test_d" not in default.stdout, default.stdout
    assert "test_d" in only_drift.stdout and "test_n" not in only_drift.stdout, only_drift.stdout
