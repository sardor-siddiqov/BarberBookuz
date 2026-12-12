from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError
from .models import User


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(
        label='Elektron pochta',
        error_messages={
            'required': 'Elektron pochta manzilini kiriting.',
            'invalid': 'Elektron pochta manzilini to‘g‘ri kiriting.',
        },
    )

    error_messages = {
        'password_mismatch': 'Kiritilgan parollar bir-biriga mos kelmadi.',
    }

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'phone', 'email', 'role', 'password1', 'password2')
        labels = {
            'first_name': 'Ism', 'last_name': 'Familiya', 'username': 'Foydalanuvchi nomi',
            'phone': 'Telefon raqami', 'role': 'Foydalanuvchi turi',
        }
        error_messages = {
            'username': {
                'invalid': 'Foydalanuvchi nomida faqat harflar, raqamlar va @ . + - _ belgilaridan foydalaning.',
                'unique': 'Bu foydalanuvchi nomi band. Boshqa nom tanlang.',
                'required': 'Foydalanuvchi nomini kiriting.',
            },
            'email': {
                'invalid': 'Elektron pochta manzilini to‘g‘ri kiriting.',
                'required': 'Elektron pochta manzilini kiriting.',
            },
            'phone': {
                'required': 'Telefon raqamini kiriting.',
            },
            'role': {
                'required': 'Foydalanuvchi turini tanlang.',
                'invalid_choice': 'Foydalanuvchi turini ro‘yxatdan tanlang.',
            },
        }

    password_error_messages = {
        'password_too_similar': 'Parol shaxsiy ma’lumotlaringizga juda o‘xshash.',
        'password_too_short': 'Parol kamida 8 ta belgidan iborat bo‘lishi kerak.',
        'password_too_common': 'Ko‘p ishlatiladigan parolni tanlamang.',
        'password_entirely_numeric': 'Parol faqat raqamlardan iborat bo‘lmasligi kerak.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].help_text = (
            '150 ta belgigacha. Faqat harflar, raqamlar va @ . + - _ belgilariga ruxsat beriladi.'
        )
        self.fields['password1'].label = 'Parol'
        self.fields['password1'].help_text = (
            'Kamida 8 ta belgi kiriting. Parol ism, familiya yoki foydalanuvchi nomiga o‘xshamasin; '
            'keng tarqalgan yoki faqat raqamlardan iborat parol ishlatmang.'
        )
        self.fields['password2'].label = 'Parolni tasdiqlash'
        self.fields['password2'].help_text = 'Tasdiqlash uchun yuqorida kiritgan parolingizni qayta yozing.'
        for field in self.fields.values():
            field.error_messages['required'] = 'Bu maydonni to‘ldirish shart.'

    def validate_password_for_user(self, user, password_field_name='password2'):
        password = self.cleaned_data.get(password_field_name)
        if not password:
            return
        try:
            password_validation.validate_password(password, user)
        except ValidationError as error:
            translated_errors = [
                ValidationError(self.password_error_messages[item.code], code=item.code)
                if item.code in self.password_error_messages else item
                for item in error.error_list
            ]
            self.add_error(password_field_name, translated_errors)

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('Bu elektron pochta bilan akkaunt mavjud.')
        return email


class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Foydalanuvchi nomi')
    password = forms.CharField(label='Parol', widget=forms.PasswordInput)

    error_messages = {
        'invalid_login': 'Foydalanuvchi nomi yoki parol noto‘g‘ri.',
        'inactive': 'Bu foydalanuvchi hisobi faol emas.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].error_messages['required'] = 'Foydalanuvchi nomini kiriting.'
        self.fields['password'].error_messages['required'] = 'Parolni kiriting.'
