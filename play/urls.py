from django.urls import path

from . import views

urlpatterns = [
    path("play/", views.board),
    path("api/health", views.health),
    path("api/game/new", views.new_game),
    path("api/game/<str:game_id>", views.state),
    path("api/game/<str:game_id>/check", views.move, {"action": "check"}),
    path("api/game/<str:game_id>/add3", views.move, {"action": "add3"}),
    path("api/game/<str:game_id>/hint", views.hint),
    path("api/leaderboard", views.leaderboard),
]
