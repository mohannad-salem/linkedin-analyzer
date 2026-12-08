import re
import shutil
from io import StringIO
from pathlib import Path
from typing import Any

import pytest
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import RequestFactory

from roles.models import Line, Role, Stage, StageRule, Thresholds

ROOT = Path(__file__).resolve().parent.parent
REAL = ROOT / "role_data"
FAKE = ROOT / "tests" / "fixtures" / "fake" / "role_data"

pytestmark = pytest.mark.django_db


def load(directory: Path = REAL) -> str:
    out = StringIO()
    call_command("load_role_data", dir=str(directory), stdout=out)
    return out.getvalue()


def snapshot() -> dict[str, list[Any]]:
    return {
        "roles": list(Role.objects.values()),
        "lines": list(Line.objects.values()),
        "stages": list(Stage.objects.values()),
        "rules": list(StageRule.objects.values()),
        "thresholds": list(Thresholds.objects.values()),
    }


# 1. The data covers what the feature needs.
def test_real_data_covers_roles_lines_stages_location_and_thresholds() -> None:
    load()
    faang = Role.objects.get(slug="faang-swe")
    big4 = Role.objects.get(slug="big-four")
    assert not faang.lines.exists()
    assert set(big4.lines.values_list("slug", flat=True)) == {"audit", "tech-risk"}
    for line in big4.lines.all():
        assert line.description
        assert line.examples
    assert list(Stage.objects.values_list("slug", flat=True)) == ["entry", "2-5-years", "senior"]
    assert faang.location_country == ""  # anywhere
    assert big4.location_country == "CA"
    # A rule for every stage in every bank: 3 for FAANG, 3 per Big Four line.
    assert StageRule.objects.filter(role=faang, line=None).count() == 3
    assert StageRule.objects.filter(role=big4).count() == 6
    thresholds = Thresholds.objects.get()
    assert (thresholds.min_to_show, thresholds.early_until) == (10, 20)


# 2. Running it twice leaves the same state.
def test_loading_twice_leaves_the_same_state() -> None:
    first = load()
    before = snapshot()
    second = load()
    assert snapshot() == before
    assert "17 created" in first
    assert "0 created, 0 updated, 17 unchanged, 0 removed" in second


def test_loading_updates_changed_text_and_removes_dropped_rules(tmp_path: Path) -> None:
    data = tmp_path / "role_data"
    shutil.copytree(REAL, data)
    load(data)
    role_file = data / "roles" / "faang-swe.toml"
    text = role_file.read_text()
    text = text.replace("Software engineers at large", "Engineers at large")
    # Drop the senior rule (the last table in the file).
    text = text[: text.rindex("[[stage_rules]]")]
    role_file.write_text(text)
    # A role must still cover every stage, so this edit is refused and changes nothing.
    before = snapshot()
    with pytest.raises(CommandError, match="no rule for stage 'senior'"):
        load(data)
    assert snapshot() == before
    # Changing only the description updates in place.
    role_file.write_text(role_file.read_text() + _rule("senior", "New rule."))
    out = load(data)
    assert "2 updated" in out  # the description and the senior rule
    assert StageRule.objects.get(role__slug="faang-swe", stage__slug="senior").rule == "New rule."
    assert Role.objects.get(slug="faang-swe").description.startswith("Engineers at large")


def _rule(stage: str, rule: str) -> str:
    return f'\n[[stage_rules]]\nstage = "{stage}"\nrule = "{rule}"\n'


# 3. A bad field fails with an error naming the file and the field.
def edit(tmp_path: Path, relative: str, old: str, new: str) -> Path:
    data = tmp_path / "role_data"
    shutil.copytree(REAL, data)
    target = data / relative
    text = target.read_text()
    assert old in text
    target.write_text(text.replace(old, new, 1))
    return data


BAD_FIELDS = [
    ("roles/big-four.toml", 'name = "Big Four"', "", "name"),
    ("roles/big-four.toml", 'name = "Big Four"', "name = 5", "name"),
    (
        "roles/big-four.toml",
        'description = "Professional',
        '# description = "Professional',
        "description",
    ),
    (
        "roles/big-four.toml",
        'location_country = "CA"',
        'location_country = "Canada"',
        "location_country",
    ),
    ("roles/big-four.toml", "location_rule = ", "location_rules = ", "location_rule"),
    ("roles/big-four.toml", 'slug = "big-four"', 'slug = "big-four"\ncolour = "red"', "colour"),
    ("roles/big-four.toml", 'slug = "big-four"', 'slug = "Big Four"', "slug"),
    ("roles/big-four.toml", 'slug = "audit"', 'slug = "tech-risk"', "lines[1].slug"),
    (
        "roles/big-four.toml",
        'examples = [\n  "External audit of financial statements",',
        "examples = [\n  5,",
        "lines[0].examples",
    ),
    (
        "roles/big-four.toml",
        'line = "audit"\nstage = "entry"',
        'line = "tax"\nstage = "entry"',
        "stage_rules[0].line",
    ),
    (
        "roles/big-four.toml",
        'line = "audit"\nstage = "entry"',
        'line = "audit"\nstage = "mid"',
        "stage_rules[0].stage",
    ),
    (
        "roles/faang-swe.toml",
        'stage = "entry"',
        'line = "x"\nstage = "entry"',
        "stage_rules[0].line",
    ),
    ("stages.toml", "order = 2", 'order = "two"', "stages[1].order"),
    ("stages.toml", "order = 2", "order = 1", "stages[1].order"),
    ("thresholds.toml", "min_to_show = 10", "min_to_show = 0", "min_to_show"),
    ("thresholds.toml", "early_until = 20", "early_until = 10", "early_until"),
    ("thresholds.toml", "early_until = 20", "", "early_until"),
]


@pytest.mark.parametrize(("relative", "old", "new", "field_name"), BAD_FIELDS)
def test_a_bad_field_fails_naming_the_file_and_the_field(
    tmp_path: Path, relative: str, old: str, new: str, field_name: str
) -> None:
    data = edit(tmp_path, relative, old, new)
    with pytest.raises(CommandError) as caught:
        load(data)
    message = str(caught.value)
    assert relative in message
    assert f"field '{field_name}'" in message
    assert Role.objects.count() == 0  # nothing was loaded


def test_malformed_toml_names_the_file(tmp_path: Path) -> None:
    data = edit(tmp_path, "roles/faang-swe.toml", 'slug = "faang-swe"', "slug = ")
    with pytest.raises(CommandError, match=r"roles/faang-swe\.toml: field '\(file\)'"):
        load(data)


# 4. The admin is read-only.
def test_admin_has_no_add_change_or_delete_for_any_role_data() -> None:
    load()
    user = get_user_model().objects.create_superuser("admin@example.com", "admin@example.com", "x")
    request = RequestFactory().get("/admin/")
    request.user = user
    models = [Role, Line, Stage, StageRule, Thresholds]
    for model in models:
        model_admin = admin.site._registry[model]
        assert model_admin.has_view_permission(request)
        assert not model_admin.has_add_permission(request)
        assert not model_admin.has_change_permission(request)
        assert not model_admin.has_delete_permission(request)
        assert model_admin.get_actions(request) == {}


# 5. A made-up third role loads, with lines and stages, and no code changes.
def test_a_fake_third_role_loads_with_its_lines_and_stages() -> None:
    load()
    load(FAKE)
    wizard = Role.objects.get(slug="fake-wizard")
    assert set(wizard.lines.values_list("slug", flat=True)) == {"fire", "ice"}
    assert Stage.objects.filter(slug__in=["novice", "expert"]).count() == 2
    assert StageRule.objects.filter(role=wizard).count() == 4
    assert wizard.location_country == "AT"
    assert Thresholds.objects.get().min_to_show == 3
    # The real roles are still there.
    assert Role.objects.filter(slug__in=["faang-swe", "big-four"]).count() == 2


# 6. No names are hard-coded.
def test_no_role_line_or_stage_name_is_hard_coded_in_the_roles_app() -> None:
    load()
    names = {
        word.lower()
        for word in [*Role.objects.values_list("slug", flat=True)]
        + [*Role.objects.values_list("name", flat=True)]
        + [*Line.objects.values_list("slug", flat=True)]
        + [*Line.objects.values_list("name", flat=True)]
        + [*Stage.objects.values_list("slug", flat=True)]
        + [*Stage.objects.values_list("name", flat=True)]
    }
    names |= {"faang", "swe", "big four", "audit", "senior"}
    sources = [*(ROOT / "roles").rglob("*.py")]
    sources = [p for p in sources if "migrations" not in p.parts]
    assert sources
    for path in sources:
        code = re.sub(r'""".*?"""', "", path.read_text(), flags=re.S).lower()
        code = "\n".join(line for line in code.splitlines() if not line.lstrip().startswith("#"))
        for name in names:
            assert name not in code, f"{name!r} is hard-coded in {path.relative_to(ROOT)}"
