from django.contrib import admin
from .models import BarberProfile, CustomerProfile, Service, WorkingHour, BreakTime

admin.site.register(BarberProfile)
admin.site.register(CustomerProfile)
admin.site.register(Service)
admin.site.register(WorkingHour)
admin.site.register(BreakTime)
