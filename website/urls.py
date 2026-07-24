from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('book-consultation/', views.book_consultation, name='book_consultation'),
    path('contact/', views.contact, name='contact'),
    path('downloads-publications/', views.downloads, name='downloads'),
]
