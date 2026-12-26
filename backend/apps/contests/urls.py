from django.urls import include, path

from . import exports, views

urlpatterns = [
    path("teams/", include("apps.teams.urls")),
    path("contests/", views.contests, name="contests"),
    path("contests/history/", views.history, name="contest-history"),
    path("contests/<int:contest_id>/", views.detail, name="contest-detail"),
    path("contests/<int:contest_id>/register/", views.register, name="contest-register"),
    path("contests/<int:contest_id>/virtual/", views.virtual, name="contest-virtual"),
    path("contests/<int:contest_id>/export/<str:kind>/", exports.export, name="contest-export"),
]
