from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.customer_dashboard, name='dashboard'),
    path('appointments/', views.customer_appointments, name='appointments'),
    path('appointment/<int:pk>/', views.appointment_detail_customer, name='appointment_detail'),
    path('book/', views.book_appointment, name='book'),
    path('profile/', views.customer_profile, name='profile'),
    path('appointment/<int:pk>/cancel/', views.customer_cancel, name='appointment_cancel'),
]
