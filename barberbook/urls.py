"""
URL configuration for barberbook project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from barbers import views as barber_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', barber_views.home, name='home'),
    path('about/', barber_views.about, name='about'),
    path('barbers/', barber_views.barber_list, name='barbers'),
    path('search-barber/', barber_views.search_barber, name='search_barber'),
    path('', include('accounts.urls')),
    path('customer/', include(('appointments.customer_urls', 'customer'), namespace='customer')),
    path('barber/', include(('appointments.barber_urls', 'barber'), namespace='barber')),
    path('barber/<str:username>/', barber_views.public_profile, name='barber_profile'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
