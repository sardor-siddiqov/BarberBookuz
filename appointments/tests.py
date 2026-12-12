from datetime import date, time, timedelta
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from barbers.models import BarberProfile, CustomerProfile, Service, WorkingHour
from .forms import ReviewForm
from .models import Appointment, Review


class BarberBookTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.barber = User.objects.create_user(
            username='ali_barber', password='Test12345!', role='barber',
            phone='+998901234567', first_name='Ali'
        )
        BarberProfile.objects.create(user=self.barber)
        self.customer = User.objects.create_user(
            username='olim', password='Test12345!', role='customer',
            phone='+998901111111', first_name='Olim'
        )
        CustomerProfile.objects.create(user=self.customer)
        self.service = Service.objects.create(
            barber=self.barber, name='Soch olish', price=50000, duration=30
        )
        WorkingHour.objects.create(
            barber=self.barber, weekday=date.today().weekday(),
            start_time=time(9, 0), end_time=time(20, 0), is_working=True
        )

    def test_search_excludes_customers(self):
        response = self.client.get(reverse('search_barber'), {'q': 'olim'})
        self.assertNotContains(response, '@olim')

    def test_customer_appointments_page_keeps_filter_and_actions(self):
        appointment = Appointment.objects.create(
            customer=self.customer, barber=self.barber, service=self.service,
            appointment_date=date.today() + timedelta(days=1),
            start_time=time(10, 0), end_time=time(10, 30),
        )
        self.client.login(username='olim', password='Test12345!')

        response = self.client.get(reverse('customer:appointments'), {'status': 'pending'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Kutilmoqda')
        self.assertContains(response, reverse('customer:appointment_detail', args=[appointment.pk]))
        self.assertContains(response, reverse('customer:appointment_cancel', args=[appointment.pk]))

    def test_barber_appointments_keep_status_actions(self):
        appointment = Appointment.objects.create(
            customer=self.customer, barber=self.barber, service=self.service,
            appointment_date=date.today() + timedelta(days=1),
            start_time=time(10, 0), end_time=time(10, 30),
        )
        self.client.login(username='ali_barber', password='Test12345!')

        response = self.client.get(reverse('barber:appointments'), {'status': 'pending'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Olim')
        self.assertContains(response, 'Tasdiqlash')
        self.assertContains(response, 'Rad etish')
        self.assertContains(response, reverse('barber:appointment_action', args=[appointment.pk, 'confirm']))

        response = self.client.post(reverse('barber:appointment_action', args=[appointment.pk, 'confirm']))

        self.assertRedirects(response, reverse('barber:appointments'))
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.Status.CONFIRMED)

    def test_completed_appointment_rejects_rating_above_five(self):
        appointment = Appointment.objects.create(
            customer=self.customer, barber=self.barber, service=self.service,
            appointment_date=date.today() - timedelta(days=1),
            start_time=time(10, 0), end_time=time(10, 30),
            status=Appointment.Status.COMPLETED,
        )
        self.client.login(username='olim', password='Test12345!')

        response = self.client.post(
            reverse('customer:appointment_detail', args=[appointment.pk]),
            {'rating': '8', 'comment': 'Sinov bahosi'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '1 dan 5 gacha bo‘lgan bahoni tanlang.')
        self.assertFalse(Review.objects.filter(appointment=appointment).exists())

    def test_review_form_accepts_maximum_rating(self):
        form = ReviewForm(data={'rating': '5', 'comment': 'A’lo xizmat.'})

        self.assertTrue(form.is_valid(), form.errors)

    def test_role_dashboard_isolated(self):
        self.client.login(username='olim', password='Test12345!')
        response = self.client.get(reverse('barber:dashboard'))
        self.assertEqual(response.status_code, 403)

    def test_customer_cannot_cancel_other_appointment(self):
        appointment = Appointment.objects.create(
            customer=self.customer, barber=self.barber, service=self.service,
            appointment_date=date.today() + timedelta(days=1),
            start_time=time(10, 0), end_time=time(10, 30),
        )
        other = get_user_model().objects.create_user(
            username='boshqa', password='Test12345!', role='customer', phone='+998902222222'
        )
        self.client.login(username='boshqa', password='Test12345!')
        response = self.client.post(reverse('customer:appointment_cancel', args=[appointment.pk]))
        self.assertEqual(response.status_code, 404)
