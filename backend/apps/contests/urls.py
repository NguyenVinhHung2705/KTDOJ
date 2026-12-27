from django.urls import include, path

from . import exports, private, views

urlpatterns = [
    path("teams/", include("apps.teams.urls")),
    path("contests/", views.contests, name="contests"),
    path("contests/private/", private.create),
    path("contests/mine/", private.mine),
    path("contests/invite/preview/", private.preview),
    path("contests/invite/join/", private.join),
    path("contests/<int:contest_id>/private/", private.edit),
    path("contests/<int:contest_id>/invite/rotate/", private.rotate),
    path("contests/<int:contest_id>/remove/", private.remove),
    path("contests/<int:contest_id>/cancel/", private.cancel),
    path("contests/<int:contest_id>/announce/", private.announce),
    path("contests/history/", views.history, name="contest-history"),
    path("contests/<int:contest_id>/", views.detail, name="contest-detail"),
    path("contests/<int:contest_id>/register/", views.register, name="contest-register"),
    path("contests/<int:contest_id>/virtual/", views.virtual, name="contest-virtual"),
    path("contests/<int:contest_id>/export/<str:kind>/", exports.export, name="contest-export"),
]
