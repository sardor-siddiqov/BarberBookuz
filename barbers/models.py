from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class BarberProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='barber_profile')
    profile_image = models.ImageField(upload_to='barbers/', blank=True)
    shop_name = models.CharField(max_length=150, blank=True)
    description = models.TextField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name()} (@{self.user.username})"


class CustomerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='customer_profile')
    profile_image = models.ImageField(upload_to='customers/', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Service(models.Model):
    barber = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    duration = models.PositiveIntegerField(validators=[MinValueValidator(5)])
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['barber', 'name'], name='unique_barber_service')]

    def __str__(self):
        return self.name


class WorkingHour(models.Model):
    class Weekday(models.IntegerChoices):
        MONDAY = 0, 'Dushanba'
        TUESDAY = 1, 'Seshanba'
        WEDNESDAY = 2, 'Chorshanba'
        THURSDAY = 3, 'Payshanba'
        FRIDAY = 4, 'Juma'
        SATURDAY = 5, 'Shanba'
        SUNDAY = 6, 'Yakshanba'

    barber = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='working_hours')
    weekday = models.IntegerField(choices=Weekday.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_working = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['barber', 'weekday'], name='unique_barber_weekday')]


class BreakTime(models.Model):
    barber = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='break_times')
    weekday = models.IntegerField(choices=WorkingHour.Weekday.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
