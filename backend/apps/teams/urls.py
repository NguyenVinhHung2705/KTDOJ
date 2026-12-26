from django.urls import path

from . import views

urlpatterns = [
    path("", views.teams, name="teams"),
    path("<int:team_id>/", views.update_team, name="team-action"),
]
