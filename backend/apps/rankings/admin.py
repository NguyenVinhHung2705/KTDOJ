from django.contrib import admin
from apps.administration.display import ManagedAdmin
from .models import RatingPolicy, RatingBatch

@admin.register(RatingPolicy)
class PolicyAdmin(ManagedAdmin):
    def get_queryset(self, request):
        return super().get_queryset(request).filter(contest__owner__isnull=True)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "contest":
            kwargs["queryset"] = db_field.related_model.objects.filter(owner__isnull=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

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
