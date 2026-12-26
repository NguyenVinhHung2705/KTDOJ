from django.contrib import admin

from .models import Team


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "owner")
    search_fields = ("name", "owner__username")
    readonly_fields = ("name", "owner", "members", "invitations")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
