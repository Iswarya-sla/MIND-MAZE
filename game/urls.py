from django.contrib.auth import views as auth_views
from django.urls import path
from . import views
from .forms import StyledAuthenticationForm

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(
        template_name="game/login.html", authentication_form=StyledAuthenticationForm
    ), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("level/<int:level_id>/", views.level_detail, name="level_detail"),
    path("submit/<int:puzzle_id>/", views.submit_answer, name="submit_answer"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
    path("level/<int:level_id>/unlock/", views.unlock_level,name="unlock_level"),
]
