from django.urls import path
from . import views
app_name = "stackbase"
urlpatterns = [
    path("", views.home, name="home"),
    path("base/", views.base, name="base"),
    path("questions/", views.QuestionListView.as_view(), name="question_list"),
    # Correct - using underscore
    path("questions/<int:pk>/", views.QuestionDetailView.as_view(), name="question_detail"),
    path("questions/new/", views.QuestionCreateView.as_view(), name="question_create"),
    path("questions/<int:pk>/update/", views.QuestionUpdateView.as_view(), name="question_update"),
    path("questions/<int:pk>/delete/", views.QuestionDeleteView.as_view(), name="question_delete"),
    path("questions/<int:pk>/comment/", views.AddCommentView.as_view(), name="question-comment"),
    path("questions/<int:pk>/like/", views.like_view, name="like_post"),
    path("ai/suggest/", views.ai_suggest, name="ai_suggest"),
    
]

    
    


