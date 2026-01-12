# stackusers/urls.py
from django.urls import path
from . import views

app_name = 'stackusers'
urlpatterns = [
    path('login/', views.login_page, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),  # This should exist
    path('profile/update/', views.profile_update, name='profile_update'),  # Add this

]
