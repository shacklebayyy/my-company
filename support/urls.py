from django.urls import path
from . import views

urlpatterns = [
    path('', views.ticket_list, name='ticket_list'),
    path('new/', views.ticket_create, name='ticket_create'),
    path('<uuid:pk>/', views.ticket_detail, name='ticket_detail'),
    path('<uuid:pk>/close/', views.ticket_close, name='ticket_close'),
]
