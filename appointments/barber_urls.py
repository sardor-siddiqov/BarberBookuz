from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.barber_dashboard, name='dashboard'),
    path('appointments/', views.barber_appointments, name='appointments'),
    path('appointment/<int:pk>/', views.appointment_detail_barber, name='appointment_detail'),
    path('appointment/<int:pk>/<str:action>/', views.appointment_action, name='appointment_action'),
    path('services/', views.barber_services, name='services'),
    path('schedule/', views.barber_schedule, name='schedule'),
    path('profile/', views.barber_profile, name='profile'),
    path('customers/', views.barber_customers, name='customers'),
]
