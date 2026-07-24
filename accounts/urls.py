from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.portal_login, name='portal_login'),
    path('logout/', views.portal_logout, name='portal_logout'),
    path('register/', views.portal_register, name='portal_register'),
    path('setup/company/', views.company_setup, name='company_setup'),
    path('dashboard/', views.portal_dashboard, name='portal_dashboard'),
    path('profile/', views.profile, name='portal_profile'),
    path('notifications/<int:pk>/read/', views.mark_notification_read, name='mark_notif_read'),
    path('clients/', views.client_list, name='client_list'),
    path('company/<uuid:pk>/', views.company_detail, name='company_detail'),
]
