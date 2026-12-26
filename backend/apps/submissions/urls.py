from django.urls import path
from . import views

urlpatterns = [
    path("judge/", views.status), path("submit/", views.submit),
    path("submissions/", views.submissions),
    path("submissions/<int:pk>/", views.result),
    path("submissions/<int:pk>/rejudge/", views.rejudge),
]
