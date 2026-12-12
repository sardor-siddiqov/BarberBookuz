from django import forms
from .models import BarberProfile, CustomerProfile, Service, WorkingHour, BreakTime


class BarberProfileForm(forms.ModelForm):
    class Meta:
        model = BarberProfile
        fields = ('profile_image', 'shop_name', 'description', 'address', 'phone')
        labels = {'profile_image': 'Profil rasmi', 'shop_name': 'Sartaroshxona nomi', 'description': 'O‘zingiz haqingizda', 'address': 'Manzil', 'phone': 'Telefon raqami'}


class CustomerProfileForm(forms.ModelForm):
    class Meta:
        model = CustomerProfile
        fields = ('profile_image',)
        labels = {'profile_image': 'Profil rasmi'}


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ('name', 'description', 'price', 'duration', 'is_active')
        labels = {'name': 'Xizmat nomi', 'description': 'Izoh', 'price': 'Narx', 'duration': 'Davomiylik (daqiqa)', 'is_active': 'Faol'}


class WorkingHourForm(forms.ModelForm):
    class Meta:
        model = WorkingHour
        fields = ('weekday', 'start_time', 'end_time', 'is_working')
        labels = {'weekday': 'Hafta kuni', 'start_time': 'Boshlanish vaqti', 'end_time': 'Tugash vaqti', 'is_working': 'Ish kuni'}

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get('start_time'), cleaned.get('end_time')
        if start and end and start >= end:
            raise forms.ValidationError('Tugash vaqti boshlanish vaqtidan keyin bo‘lishi kerak.')
        return cleaned


class BreakTimeForm(forms.ModelForm):
    class Meta:
        model = BreakTime
        fields = ('weekday', 'start_time', 'end_time')
        labels = {'weekday': 'Hafta kuni', 'start_time': 'Boshlanish', 'end_time': 'Tugash'}

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get('start_time'), cleaned.get('end_time')
        if start and end and start >= end:
            raise forms.ValidationError('Tugash vaqti boshlanish vaqtidan keyin bo‘lishi kerak.')
        return cleaned
