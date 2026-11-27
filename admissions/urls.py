from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('courses/', views.course_list, name='course_list'),
    path('courses/<int:pk>/', views.course_detail, name='course_detail'),
    path('apply/', views.apply, name='apply'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('applications/<str:number>/', views.application_detail, name='application_detail'),
    path('applications/<str:number>/receipt/', views.receipt, name='receipt'),
    path('applications/<str:number>/withdraw/', views.withdraw, name='withdraw'),
    path('track/', views.track, name='track'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
