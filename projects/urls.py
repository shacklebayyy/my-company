from django.urls import path
from . import views

urlpatterns = [
    path('', views.project_list, name='project_list'),
    path('<uuid:pk>/', views.project_detail, name='project_detail'),
    path('<uuid:pk>/status/', views.project_update_status, name='project_update_status'),
    path('milestones/<int:pk>/status/', views.milestone_update_status, name='milestone_update_status'),
]
