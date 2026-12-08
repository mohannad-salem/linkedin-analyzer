"""Reading role data files and loading them into the database (D-034, D-038).

Every file is read and checked before anything is written, so a bad file changes nothing.
No role, line or stage name is written here (D-007): everything comes from the files.
"""

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from django.conf import settings
from django.db import transaction

from roles.models import Line, Role, Stage, StageRule, Thresholds

DEFAULT_DIR = Path(settings.BASE_DIR) / "role_data"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
COUNTRY_RE = re.compile(r"^[A-Z]{2}$")


class RoleDataError(Exception):
    """A role data file is bad. The message names the file and the field."""

    def __init__(self, file: Path, field_name: str, problem: str) -> None:
        self.file = file
        self.field_name = field_name
        super().__init__(f"{_display(file)}: field '{field_name}': {problem}")


def _display(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(Path(settings.BASE_DIR).resolve()))
    except ValueError:
        return str(path)


@dataclass
class LineData:
    slug: str
    name: str
    description: str
    examples: list[str]


@dataclass
class StageRuleData:
    stage: str
    line: str | None
    rule: str


@dataclass
class RoleFileData:
    slug: str
    name: str
    description: str
    location_rule: str
    location_country: str
    lines: list[LineData] = field(default_factory=list)
    stage_rules: list[StageRuleData] = field(default_factory=list)


@dataclass
class StageData:
    slug: str
    name: str
    order: int


@dataclass
class RoleData:
    stages: list[StageData]
    min_to_show: int
    early_until: int
    roles: list[RoleFileData]


@dataclass
class LoadResult:
    created: int = 0
    updated: int = 0
    unchanged: int = 0
    removed: int = 0

    @property
    def changed(self) -> bool:
        return bool(self.created or self.updated or self.removed)


# ---- Reading and checking -------------------------------------------------------------


def _read(path: Path) -> dict[str, Any]:
    try:
        with path.open("rb") as handle:
            return tomllib.load(handle)
    except FileNotFoundError:
        raise RoleDataError(path, "(file)", "file not found") from None
    except tomllib.TOMLDecodeError as exc:
        raise RoleDataError(path, "(file)", f"not valid TOML ({exc})") from None


def _check_keys(
    path: Path,
    table: dict[str, Any],
    where: str,
    required: set[str],
    optional: frozenset[str] = frozenset(),
) -> None:
    prefix = f"{where}." if where else ""
    for key in sorted(required - table.keys()):
        raise RoleDataError(path, prefix + key, "missing")
    for key in sorted(table.keys() - required - optional):
        raise RoleDataError(path, prefix + key, "unknown field")


def _text(path: Path, table: dict[str, Any], where: str, key: str, *, blank: bool = False) -> str:
    value = table[key]
    name = f"{where}.{key}" if where else key
    if not isinstance(value, str):
        raise RoleDataError(path, name, "must be text")
    if not blank and not value.strip():
        raise RoleDataError(path, name, "must not be empty")
    return value.strip()


def _slug(path: Path, table: dict[str, Any], where: str, key: str) -> str:
    value = _text(path, table, where, key)
    if not SLUG_RE.match(value):
        name = f"{where}.{key}" if where else key
        raise RoleDataError(path, name, "must be lowercase letters, digits and single dashes")
    return value


def _int(path: Path, table: dict[str, Any], key: str) -> int:
    value = table[key]
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise RoleDataError(path, key, "must be a whole number of 1 or more")
    return value


def _array(path: Path, table: dict[str, Any], key: str, *, required: bool) -> list[Any]:
    if key not in table:
        if required:
            raise RoleDataError(path, key, "missing")
        return []
    value = table[key]
    if not isinstance(value, list) or not value:
        raise RoleDataError(path, key, "must be a non-empty list")
    return value


def _entries(
    path: Path, table: dict[str, Any], key: str, *, required: bool
) -> list[dict[str, Any]]:
    items = _array(path, table, key, required=required)
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise RoleDataError(path, f"{key}[{index}]", "must be a table")
    return items


def read_stages(path: Path) -> list[StageData]:
    table = _read(path)
    _check_keys(path, table, "", {"stages"})
    stages: list[StageData] = []
    for index, item in enumerate(_entries(path, table, "stages", required=True)):
        where = f"stages[{index}]"
        _check_keys(path, item, where, {"slug", "name", "order"})
        stage = StageData(
            slug=_slug(path, item, where, "slug"),
            name=_text(path, item, where, "name"),
            order=_nested_int(path, item, where, "order"),
        )
        if any(s.slug == stage.slug for s in stages):
            raise RoleDataError(path, f"{where}.slug", f"duplicate stage '{stage.slug}'")
        if any(s.order == stage.order for s in stages):
            raise RoleDataError(path, f"{where}.order", f"duplicate order {stage.order}")
        stages.append(stage)
    return stages


def _nested_int(path: Path, table: dict[str, Any], where: str, key: str) -> int:
    value = table[key]
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise RoleDataError(path, f"{where}.{key}", "must be a whole number of 1 or more")
    return value


def read_thresholds(path: Path) -> tuple[int, int]:
    table = _read(path)
    _check_keys(path, table, "", {"min_to_show", "early_until"})
    low = _int(path, table, "min_to_show")
    high = _int(path, table, "early_until")
    if high <= low:
        raise RoleDataError(path, "early_until", "must be greater than min_to_show")
    return low, high


def read_role(path: Path, stage_slugs: set[str]) -> RoleFileData:
    table = _read(path)
    _check_keys(
        path,
        table,
        "",
        {"slug", "name", "description", "location_rule", "location_country", "stage_rules"},
        frozenset({"lines"}),
    )
    role = RoleFileData(
        slug=_slug(path, table, "", "slug"),
        name=_text(path, table, "", "name"),
        description=_text(path, table, "", "description"),
        location_rule=_text(path, table, "", "location_rule"),
        location_country=_text(path, table, "", "location_country", blank=True),
    )
    if role.slug != path.stem:
        raise RoleDataError(path, "slug", f"must match the file name ('{path.stem}')")
    if role.location_country and not COUNTRY_RE.match(role.location_country):
        raise RoleDataError(
            path, "location_country", "must be empty or a two-letter capital country code"
        )

    for index, item in enumerate(_entries(path, table, "lines", required=False)):
        where = f"lines[{index}]"
        _check_keys(path, item, where, {"slug", "name", "description", "examples"})
        examples = item["examples"]
        if (
            not isinstance(examples, list)
            or not examples
            or not all(isinstance(e, str) and e.strip() for e in examples)
        ):
            raise RoleDataError(path, f"{where}.examples", "must be a list of non-empty text")
        line = LineData(
            slug=_slug(path, item, where, "slug"),
            name=_text(path, item, where, "name"),
            description=_text(path, item, where, "description"),
            examples=[e.strip() for e in examples],
        )
        if any(existing.slug == line.slug for existing in role.lines):
            raise RoleDataError(path, f"{where}.slug", f"duplicate line '{line.slug}'")
        role.lines.append(line)

    line_slugs = {line.slug for line in role.lines}
    seen: set[tuple[str | None, str]] = set()
    for index, item in enumerate(_entries(path, table, "stage_rules", required=True)):
        where = f"stage_rules[{index}]"
        _check_keys(path, item, where, {"stage", "rule"}, frozenset({"line"}))
        stage = _slug(path, item, where, "stage")
        if stage not in stage_slugs:
            raise RoleDataError(path, f"{where}.stage", f"unknown stage '{stage}'")
        line_slug: str | None = None
        if line_slugs:
            if "line" not in item:
                raise RoleDataError(path, f"{where}.line", "missing (this role has lines)")
            line_slug = _slug(path, item, where, "line")
            if line_slug not in line_slugs:
                raise RoleDataError(path, f"{where}.line", f"unknown line '{line_slug}'")
        elif "line" in item:
            raise RoleDataError(path, f"{where}.line", "this role has no lines")
        if (line_slug, stage) in seen:
            raise RoleDataError(path, where, "duplicate rule for this line and stage")
        seen.add((line_slug, stage))
        role.stage_rules.append(
            StageRuleData(stage=stage, line=line_slug, rule=_text(path, item, where, "rule"))
        )

    for line_key in sorted(line_slugs) or [None]:  # type: ignore[list-item]
        for stage_slug in sorted(stage_slugs):
            if (line_key, stage_slug) not in seen:
                suffix = f" for line '{line_key}'" if line_key else ""
                raise RoleDataError(
                    path, "stage_rules", f"no rule for stage '{stage_slug}'{suffix}"
                )
    return role


def read_role_data(directory: Path = DEFAULT_DIR) -> RoleData:
    stages = read_stages(directory / "stages.toml")
    low, high = read_thresholds(directory / "thresholds.toml")
    stage_slugs = {s.slug for s in stages}
    role_files = sorted((directory / "roles").glob("*.toml"))
    if not role_files:
        raise RoleDataError(directory / "roles", "(folder)", "no role files found")
    roles = [read_role(path, stage_slugs) for path in role_files]
    return RoleData(stages=stages, min_to_show=low, early_until=high, roles=roles)


# ---- Loading --------------------------------------------------------------------------


def _upsert(
    model: type[Any], lookup: dict[str, Any], values: dict[str, Any], result: LoadResult
) -> Any:
    obj, created = model.objects.get_or_create(**lookup, defaults=values)
    if created:
        result.created += 1
        return obj
    dirty = [name for name, value in values.items() if getattr(obj, name) != value]
    if dirty:
        for name in dirty:
            setattr(obj, name, values[name])
        obj.save(update_fields=dirty)
        result.updated += 1
    else:
        result.unchanged += 1
    return obj


@transaction.atomic
def load_role_data(directory: Path = DEFAULT_DIR) -> LoadResult:
    """Make the database match the files. Safe to run again: a second run changes nothing.

    Roles, lines and stages missing from the files are left alone (later tables point at
    them); stage rules inside a loaded role that are no longer in its file are removed.
    """
    data = read_role_data(directory)
    result = LoadResult()

    stages: dict[str, Stage] = {}
    for stage_data in data.stages:
        stages[stage_data.slug] = _upsert(
            Stage,
            {"slug": stage_data.slug},
            {"name": stage_data.name, "order": stage_data.order},
            result,
        )

    _upsert(
        Thresholds,
        {"pk": 1},
        {"min_to_show": data.min_to_show, "early_until": data.early_until},
        result,
    )

    for role_data in data.roles:
        role = _upsert(
            Role,
            {"slug": role_data.slug},
            {
                "name": role_data.name,
                "description": role_data.description,
                "location_rule": role_data.location_rule,
                "location_country": role_data.location_country,
            },
            result,
        )
        lines: dict[str, Line] = {}
        for line_data in role_data.lines:
            lines[line_data.slug] = _upsert(
                Line,
                {"role": role, "slug": line_data.slug},
                {
                    "name": line_data.name,
                    "description": line_data.description,
                    "examples": line_data.examples,
                },
                result,
            )
        keep: list[int] = []
        for rule_data in role_data.stage_rules:
            line = lines[rule_data.line] if rule_data.line else None
            rule = _upsert(
                StageRule,
                {"role": role, "line": line, "stage": stages[rule_data.stage]},
                {"rule": rule_data.rule},
                result,
            )
            keep.append(rule.pk)
        stale = StageRule.objects.filter(role=role).exclude(pk__in=keep)
        result.removed += stale.count()
        stale.delete()
    return result
