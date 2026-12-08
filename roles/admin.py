"""Role data in the admin is read-only (D-034): it changes only through pull requests."""

from typing import Any

from django.contrib import admin
from django.http import HttpRequest

from roles.models import Line, Role, Stage, StageRule, Thresholds


class ReadOnlyAdmin(admin.ModelAdmin):
    actions = None

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False


@admin.register(Role)
class RoleAdmin(ReadOnlyAdmin):
    list_display = ("name", "slug", "location_country", "location_rule")


@admin.register(Line)
class LineAdmin(ReadOnlyAdmin):
    list_display = ("name", "role", "slug")


@admin.register(Stage)
class StageAdmin(ReadOnlyAdmin):
    list_display = ("name", "slug", "order")


@admin.register(StageRule)
class StageRuleAdmin(ReadOnlyAdmin):
    list_display = ("role", "line", "stage", "rule")


@admin.register(Thresholds)
class ThresholdsAdmin(ReadOnlyAdmin):
    list_display = ("min_to_show", "early_until")
