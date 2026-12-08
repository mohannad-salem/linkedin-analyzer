from django.contrib import admin

from accounts.models import AllowedEmail


@admin.register(AllowedEmail)
class AllowedEmailAdmin(admin.ModelAdmin):
    list_display = ("email", "added_at")
    search_fields = ("email",)
    readonly_fields = ("added_at",)
