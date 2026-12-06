from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='home'),
    path('login/', views.user_login, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('internship/create/', views.create_internship_request, name='create_internship_request'),
    path('internship/<int:pk>/review/', views.review_internship_request, name='review_internship_request'),
    path('lecturer/', views.lecturer_dashboard, name='lecturer_dashboard'),
]
