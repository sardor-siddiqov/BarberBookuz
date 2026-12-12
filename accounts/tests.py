from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .forms import RegistrationForm


class RegistrationFormTests(TestCase):
    def test_registration_page_renders_uzbek_help_text(self):
        response = self.client.get(reverse('register'))

        self.assertContains(response, '150 ta belgigacha')
        self.assertContains(response, 'qayta yozing')
        self.assertNotContains(response, 'Required, 150 characters or fewer')

    def test_registration_help_text_is_uzbek(self):
        form = RegistrationForm()

        self.assertIn('belgilariga ruxsat beriladi', form.fields['username'].help_text)
        self.assertIn('Kamida 8 ta belgi', form.fields['password1'].help_text)
        self.assertIn('qayta yozing', form.fields['password2'].help_text)

    def test_password_similarity_error_is_uzbek(self):
        form = RegistrationForm(data={
            'first_name': 'Sardorbek',
            'last_name': 'Siddiqov',
            'username': 'mr_siddiqov',
            'phone': '+998 99 129 66 77',
            'email': 'registration-uzbek@example.com',
            'role': 'customer',
            'password1': 'Sardorbek123',
            'password2': 'Sardorbek123',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('Parol shaxsiy ma’lumotlaringizga juda o‘xshash.', form.errors['password2'])


class LoginTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='login_test_customer',
            password='SecureTestPass!42',
            role='customer',
            phone='+998901234567',
        )

    def test_valid_credentials_log_user_in_and_open_dashboard(self):
        response = self.client.post(reverse('login'), {
            'username': self.user.username,
            'password': 'SecureTestPass!42',
        })

        self.assertRedirects(response, reverse('customer:dashboard'))
        self.assertIn('_auth_user_id', self.client.session)

    def test_barber_is_redirected_to_barber_dashboard(self):
        barber = get_user_model().objects.create_user(
            username='login_test_barber',
            password='SecureTestPass!42',
            role='barber',
            phone='+998901234568',
        )

        response = self.client.post(reverse('login'), {
            'username': barber.username,
            'password': 'SecureTestPass!42',
        })

        self.assertRedirects(response, reverse('barber:dashboard'))

    def test_invalid_credentials_show_uzbek_error(self):
        response = self.client.post(reverse('login'), {
            'username': self.user.username,
            'password': 'wrong-password',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Foydalanuvchi nomi yoki parol noto‘g‘ri.')


class SessionTimeoutTests(TestCase):
    def test_customer_session_expires_after_five_minutes_and_activity_refreshes_it(self):
        user = get_user_model().objects.create_user(
            username='session_test_customer',
            password='SecureTestPass!42',
            role='customer',
            phone='+998901234569',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('customer:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'session-timeout.js')
        self.assertContains(response, 'data-timeout-ms="300000"')
        self.assertEqual(self.client.session.get_expiry_age(), 300)

        response = self.client.post(reverse('session_activity'))

        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.client.session.get_expiry_age(), 300)

    def test_barber_session_also_uses_five_minute_timeout(self):
        user = get_user_model().objects.create_user(
            username='session_test_barber',
            password='SecureTestPass!42',
            role='barber',
            phone='+998901234570',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('barber:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.session.get_expiry_age(), 300)
