from django.urls import path
from . import views

urlpatterns = [
    path("courses/", views.CourseList.as_view()),
    path("paragraphs/", views.ParagraphList.as_view()),
    path("lexemes/", views.LexemeList.as_view()),
]
