from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from barbers.models import BarberProfile, CustomerProfile
from .forms import RegistrationForm, LoginForm


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.email = form.cleaned_data['email']
        user.save()
        if user.role == user.Role.BARBER:
            BarberProfile.objects.create(user=user)
        else:
            CustomerProfile.objects.create(user=user)
        login(request, user)
        messages.success(request, 'Ro‘yxatdan o‘tish muvaffaqiyatli yakunlandi.')
        return redirect('barber:dashboard' if user.role == user.Role.BARBER else 'customer:dashboard')
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        messages.success(request, 'Tizimga muvaffaqiyatli kirdingiz.')
        return redirect('barber:dashboard' if request.user.role == 'barber' else 'customer:dashboard')
    return render(request, 'accounts/login.html', {'form': form})


@require_POST
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'Tizimdan chiqdingiz.')
    return redirect('home')


@login_required
@require_POST
def session_activity(request):
    if request.user.role not in (request.user.Role.BARBER, request.user.Role.CUSTOMER):
        return HttpResponseForbidden()
    return HttpResponse(status=204)
