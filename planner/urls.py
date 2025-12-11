# planner/urls.py
from django.urls import path
from . import views

app_name = 'planner'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    # children
    path('children/', views.child_list, name='child-list'),
    path('children/add/', views.child_create, name='child-create'),
    # schools
    path('schools/', views.school_list, name='school-list'),
    path('schools/add/', views.school_create, name='school-create'),
    # lessons
    path('lessons/add/', views.lesson_create, name='lesson-create'),
    path('lessons/', views.lesson_list, name='lesson-list'),
    # homework
    path('homeworks/', views.homework_list, name='homework-list'),
    path('homeworks/add/', views.homework_create, name='homework-create'),
    path('homeworks/<int:pk>/toggle/', views.homework_toggle, name='homework-toggle'),
    # diary
    path('diary/', views.diary_list, name='diary-list'),
    path('diary/add/', views.diary_create, name='diary-create'),
]