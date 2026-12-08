import os

import pytest


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Drift tests call the real AI. Skip them when there's no key, even with -m drift."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        return
    skip = pytest.mark.skip(reason="drift test needs ANTHROPIC_API_KEY")
    for item in items:
        if "drift" in item.keywords:
            item.add_marker(skip)
