from django.urls import path
from . import views

app_name = "words"

urlpatterns = [
    path("", views.word_list, name="home"),
    path("list/", views.word_list, name="list"),
    path("<int:pk>/", views.word_detail, name="detail"),
    path("quiz/", views.quiz_home, name="quiz_home"),
    path("quiz/question/", views.quiz_question, name="quiz_question"),
    path("quiz/answer/", views.quiz_answer, name="quiz_answer"),
    path("sentence-quiz/", views.sentence_quiz_home, name="sentence_quiz_home"),
    path("sentence-quiz/add/", views.sentence_quiz_add, name="sentence_quiz_add"),
    path("sentence-quiz/<int:pk>/edit/", views.sentence_quiz_edit, name="sentence_quiz_edit"),
    path("sentence-quiz/play/", views.sentence_quiz_play, name="sentence_quiz_play"),
]