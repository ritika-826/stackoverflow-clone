from django.urls import path
from . import views
app_name="stackai"
urlpatterns = [
    path("suggest/", views.ai_suggest, name="ai_suggest"),
]
