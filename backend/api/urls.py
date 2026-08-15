from django.urls import path
from . import views

urlpatterns = [
    path("courses/", views.CourseList.as_view()),
    path("paragraphs/", views.ParagraphList.as_view()),
    path("lexemes/", views.LexemeList.as_view()),
    path("generate/", views.GenerateStart.as_view()),
    path("generate/jobs/<int:pk>/", views.GenerateStatus.as_view()),
    path("auth/register/", views.RegisterView.as_view()),
    path("auth/login/", views.LoginView.as_view()),
    path("auth/logout/", views.LogoutView.as_view()),
    path("me/", views.MeView.as_view()),
    path("stats/", views.StatsView.as_view()),
    path("leaderboard/", views.LeaderboardView.as_view()),
]
