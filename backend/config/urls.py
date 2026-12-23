from django.urls import path

from common.health import health

urlpatterns = [
    path("api/health/", health, name="health"),
]
