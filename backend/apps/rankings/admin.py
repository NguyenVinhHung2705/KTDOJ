from django.contrib import admin
from .models import RatingPolicy, RatingBatch

admin.site.register(RatingPolicy)


@admin.register(RatingBatch)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("id","created","model_version")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
