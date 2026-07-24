from django.urls import path
from . import views

urlpatterns = [
    path('', views.proposal_list, name='proposal_list'),
    path('request/<uuid:request_id>/create/', views.proposal_create_for_request, name='proposal_create_for_request'),
    path('<uuid:pk>/', views.proposal_detail, name='proposal_detail'),
    path('<uuid:pk>/send/', views.proposal_send, name='proposal_send'),
    path('<uuid:pk>/accept/', views.proposal_accept, name='proposal_accept'),
    path('<uuid:pk>/reject/', views.proposal_reject, name='proposal_reject'),
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('invoices/<uuid:pk>/', views.invoice_detail, name='invoice_detail'),
    path('invoices/<uuid:pk>/pdf/', views.invoice_pdf, name='invoice_pdf'),
    path('invoices/<uuid:pk>/pay/', views.invoice_pay_paystack, name='invoice_payment_init'),
    path('invoices/payment/confirm/', views.invoice_paystack_callback, name='invoice_payment_confirm'),
    path('transactions/', views.transaction_list, name='transaction_list'),
]
