from django.contrib import admin
from apps.administration.display import ManagedAdmin
from .models import RatingPolicy, RatingBatch

@admin.register(RatingPolicy)
class PolicyAdmin(ManagedAdmin):
    list_display = ("contest", "rate_all", "rating_floor", "rating_ceiling")
    search_fields = ("contest__title",)


@admin.register(RatingBatch)
class RatingAdmin(ManagedAdmin):
    list_display = ("id","created","model_version")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
