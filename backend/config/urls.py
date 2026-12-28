from apps.administration.resources import redirect_admin
from django.urls import include, path
from common.health import health

urlpatterns = [
    path("admin/", redirect_admin),
    path("admin/<path:path>", redirect_admin),
    path("api/health/", health, name="health"),
    *[path("api/", include(f"apps.{app}.urls")) for app in (
        "accounts", "problems", "submissions", "contests", "visualization",
        "learning", "rankings", "administration",
    )],
]
