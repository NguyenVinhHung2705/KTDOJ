from django.contrib import admin
from apps.administration.display import ManagedAdmin

from .models import Assessment, Curriculum, Plan


@admin.register(Curriculum)
class CurriculumAdmin(ManagedAdmin):
    list_display = ("version", "algorithm", "published", "published_at")
    list_filter = ("published",)
    actions = None

    def get_readonly_fields(self, request, obj=None):
        if obj and obj.published_at:
            return ("version", "algorithm", "units", "published_at")
        return ("published_at",)

    def has_delete_permission(self, request, obj=None):
        return bool(obj and not obj.published_at and super().has_delete_permission(request, obj))


class HistoryAdmin(ManagedAdmin):
    list_select_related = ("user",)
    search_fields = ("user__username",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Assessment)
class AssessmentAdmin(HistoryAdmin):
    list_display = ("id", "user", "curriculum", "started", "finished")
    list_select_related = ("user", "curriculum")


@admin.register(Plan)
class PlanAdmin(HistoryAdmin):
    list_display = ("id", "user", "version", "created")
