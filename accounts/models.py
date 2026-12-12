from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
import re


def validate_phone(value):
    if not re.fullmatch(r'\+?[0-9 ()-]{7,20}', value):
        raise ValidationError('Telefon raqami noto‘g‘ri formatda.')


class User(AbstractUser):
    class Role(models.TextChoices):
        BARBER = 'barber', 'Sartarosh'
        CUSTOMER = 'customer', 'Mijoz'

    phone = models.CharField(max_length=20, validators=[validate_phone])
    role = models.CharField(max_length=10, choices=Role.choices)
