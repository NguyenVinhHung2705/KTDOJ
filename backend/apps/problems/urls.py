from django.urls import path
from . import views

urlpatterns = [
    path("problems/", views.catalog),
    path("collections/", views.collections),
    path("problems/<slug:code>/", views.detail),
    path("problems/<slug:code>/presence/", views.presence),
    path("problems/<slug:code>/pdf/", views.pdf),
    path("problems/<slug:code>/comments/", views.discussion),
    path("problems/<slug:code>/bookmark/", views.bookmark),
    path("proposals/", views.proposals),
]
