from django.urls import path

from . import views

urlpatterns = [
    path("list/", views.meetings, name="meetings"),
    path("favorites/", views.favorites, name="favorites"),
    path("create-project/", views.project_form, name="create"),
    path("<int:pk>/", views.detail, name="detail"),
    path("<int:pk>/edit/", views.project_form, name="edit"),
    path("<int:pk>/toggle-favorite/", views.favorite, name="favorite"),
    path("<int:pk>/toggle-participate/", views.participate, name="participate"),
    path("<int:pk>/complete/", views.complete, name="complete"),
]
