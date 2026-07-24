from django.urls import path
from . import views

urlpatterns = [
    path('', views.request_list, name='request_list'),
    path('new/', views.request_create, name='request_create'),
    path('<uuid:pk>/status/', views.request_status_update, name='request_status_update'),
    path('<uuid:pk>/', views.request_detail, name='request_detail'),
    path('hosting/', views.hosting_plans, name='hosting_plans'),
    path('hosting/manage/', views.hosting_plan_manage, name='hosting_plan_manage'),
    path('hosting/new/', views.hosting_plan_edit, name='hosting_plan_create'),
    path('hosting/<uuid:pk>/edit/', views.hosting_plan_edit, name='hosting_plan_edit'),
    path('hosting/subscribe/<uuid:plan_id>/', views.subscription_checkout, name='subscription_checkout'),
    path('hosting/callback/', views.subscription_paystack_callback, name='subscription_payment_confirm'),
    path('hosting/subscriptions/', views.my_subscriptions, name='my_subscriptions'),
    path('hosting/all-subscriptions/', views.subscription_list, name='subscription_list'),
]
