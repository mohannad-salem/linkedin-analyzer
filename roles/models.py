"""Role data tables. Rows come only from files under `role_data/` (D-034)."""

from django.db import models


class Role(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    location_rule = models.TextField()
    # Two-letter country code every reference must be based in. Empty means anywhere.
    location_country = models.CharField(max_length=2, blank=True)

    class Meta:
        ordering = ["slug"]

    def __str__(self) -> str:
        return self.name


class Line(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="lines")
    slug = models.SlugField()
    name = models.CharField(max_length=200)
    description = models.TextField()
    examples = models.JSONField(default=list)

    class Meta:
        ordering = ["role__slug", "slug"]
        constraints = [
            models.UniqueConstraint(fields=["role", "slug"], name="roles_line_unique_slug_per_role")
        ]

    def __str__(self) -> str:
        return f"{self.role.name}: {self.name}"


class Stage(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField(unique=True)

    class Meta:
        ordering = ["order"]

    def __str__(self) -> str:
        return self.name


class StageRule(models.Model):
    """What "strong" means at a stage, for a role or (where it has lines) one line (D-021)."""

    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="stage_rules")
    line = models.ForeignKey(
        Line, null=True, blank=True, on_delete=models.CASCADE, related_name="stage_rules"
    )
    stage = models.ForeignKey(Stage, on_delete=models.CASCADE, related_name="rules")
    rule = models.TextField()

    class Meta:
        ordering = ["role__slug", "line__slug", "stage__order"]
        constraints = [
            models.UniqueConstraint(
                fields=["role", "line", "stage"],
                name="roles_stagerule_unique_with_line",
                condition=models.Q(line__isnull=False),
            ),
            models.UniqueConstraint(
                fields=["role", "stage"],
                name="roles_stagerule_unique_without_line",
                condition=models.Q(line__isnull=True),
            ),
        ]

    def __str__(self) -> str:
        bank = f"{self.role.name}: {self.line.name}" if self.line else self.role.name
        return f"{bank}, {self.stage.name}"


class Thresholds(models.Model):
    """One row (id 1): the reference counts that switch a bank on (D-020)."""

    min_to_show = models.PositiveIntegerField()
    early_until = models.PositiveIntegerField()

    class Meta:
        verbose_name_plural = "thresholds"

    def __str__(self) -> str:
        return f"Show from {self.min_to_show}, early results until {self.early_until}"
