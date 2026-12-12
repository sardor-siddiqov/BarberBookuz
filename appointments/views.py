from datetime import datetime, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.contrib.auth import get_user_model
from barbers.models import Service, WorkingHour, BreakTime, BarberProfile, CustomerProfile
from barbers.forms import BarberProfileForm, CustomerProfileForm, ServiceForm, WorkingHourForm, BreakTimeForm
from .forms import ReviewForm
from .models import Appointment, Review

User = get_user_model()


def barber_only(view):
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != User.Role.BARBER:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapped


def customer_only(view):
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != User.Role.CUSTOMER:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapped


@login_required
@customer_only
def customer_dashboard(request):
    all_appointments = request.user.customer_appointments
    appointments = all_appointments.select_related('barber', 'service')[:5]
    stats = {
        'total': all_appointments.count(),
        'upcoming': all_appointments.filter(
            status__in=[Appointment.Status.PENDING, Appointment.Status.CONFIRMED]
        ).count(),
        'completed': all_appointments.filter(status=Appointment.Status.COMPLETED).count(),
    }
    return render(request, 'customer/dashboard.html', {'appointments': appointments, 'stats': stats})


@login_required
@customer_only
def customer_appointments(request):
    status = request.GET.get('status')
    appointments = request.user.customer_appointments.select_related('barber', 'service')
    if status:
        appointments = appointments.filter(status=status)
    return render(request, 'customer/appointments.html', {'appointments': appointments})


@login_required
def appointment_detail_customer(request, pk):
    appointment = get_object_or_404(Appointment.objects.select_related('barber', 'service', 'customer'), pk=pk)
    if request.user.role != User.Role.CUSTOMER or appointment.customer_id != request.user.id:
        raise PermissionDenied
    review = getattr(appointment, 'review', None)
    form = ReviewForm(request.POST or None)
    if request.method == 'POST' and appointment.status == Appointment.Status.COMPLETED and not review:
        if form.is_valid():
            review = form.save(commit=False)
            review.customer = request.user
            review.barber = appointment.barber
            review.appointment = appointment
            review.save()
            messages.success(request, 'Izoh va baho muvaffaqiyatli qo‘shildi.')
            return redirect('customer:appointment_detail', pk=pk)
    return render(request, 'customer/appointment_detail.html', {'appointment': appointment, 'review': review, 'form': form})


@login_required
@customer_only
@require_POST
def customer_cancel(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, customer=request.user)
    if appointment.status in (Appointment.Status.COMPLETED, Appointment.Status.CANCELLED):
        messages.error(request, 'Bu navbatni bekor qilib bo‘lmaydi.')
    else:
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=['status'])
        messages.success(request, 'Navbat bekor qilindi.')
    return redirect('customer:appointments')


@login_required
@customer_only
def customer_profile(request):
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
    form = CustomerProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profil ma’lumotlari saqlandi.')
        return redirect('customer:profile')
    return render(request, 'customer/profile.html', {'form': form})


def get_available_slots(barber, service, date):
    working = WorkingHour.objects.filter(barber=barber, weekday=date.weekday(), is_working=True).first()
    if not working:
        return []
    now = timezone.localtime()
    cursor = datetime.combine(date, working.start_time)
    end_day = datetime.combine(date, working.end_time)
    break_times = BreakTime.objects.filter(barber=barber, weekday=date.weekday())
    existing = Appointment.objects.filter(
        barber=barber, appointment_date=date
    ).exclude(status__in=[Appointment.Status.CANCELLED, Appointment.Status.REJECTED])

    slots = []
    while cursor + timedelta(minutes=service.duration) <= end_day:
        slot_start = cursor.time().replace(second=0, microsecond=0)
        slot_end_dt = cursor + timedelta(minutes=service.duration)
        slot_end = slot_end_dt.time().replace(second=0, microsecond=0)
        slot_datetime = timezone.make_aware(cursor, timezone.get_current_timezone())
        available = slot_datetime > now
        if available:
            for break_time in break_times:
                if slot_start < break_time.end_time and slot_end > break_time.start_time:
                    available = False
                    break
        if available:
            for appointment in existing:
                if slot_start < appointment.end_time and slot_end > appointment.start_time:
                    available = False
                    break
        if available:
            slots.append(slot_start.strftime('%H:%M'))
        cursor += timedelta(minutes=15)
    return slots


@login_required
@customer_only
def book_appointment(request):
    barber = None
    barber_username = request.GET.get('barber') or request.POST.get('barber')
    if barber_username:
        barber = get_object_or_404(User, username__iexact=barber_username, role=User.Role.BARBER)
    service_id = request.GET.get('service') or request.POST.get('service')
    date_text = request.GET.get('date') or request.POST.get('date')
    services = barber.services.filter(is_active=True) if barber else Service.objects.none()
    selected_service = services.filter(pk=service_id).first() if service_id else None

    selected_date = None
    slots = []
    if date_text:
        try:
            selected_date = datetime.strptime(date_text, '%Y-%m-%d').date()
            if barber and selected_service:
                slots = get_available_slots(barber, selected_service, selected_date)
        except ValueError:
            messages.error(request, 'Sana noto‘g‘ri formatda.')

    if request.method == 'POST' and barber and selected_service and selected_date:
        time_text = request.POST.get('time')
        try:
            start_time = datetime.strptime(time_text, '%H:%M').time()
            end_dt = datetime.combine(selected_date, start_time) + timedelta(minutes=selected_service.duration)
            end_time = end_dt.time()
        except (TypeError, ValueError):
            messages.error(request, 'Vaqtni tanlang.')
            start_time = None

        if start_time:
            try:
                with transaction.atomic():
                    User.objects.select_for_update().get(pk=barber.pk)
                    working = WorkingHour.objects.filter(
                        barber=barber, weekday=selected_date.weekday(), is_working=True
                    ).first()
                    if not working or not (working.start_time <= start_time < working.end_time):
                        raise ValueError('Vaqt sartaroshning ish vaqtidan tashqarida.')
                    if not (start_time >= timezone.localtime().time() if selected_date == timezone.localdate() else True):
                        raise ValueError('O‘tgan vaqtga navbat band qilib bo‘lmaydi.')
                    if selected_date < timezone.localdate():
                        raise ValueError('O‘tgan sanaga navbat band qilib bo‘lmaydi.')
                    for break_time in BreakTime.objects.filter(barber=barber, weekday=selected_date.weekday()):
                        if start_time < break_time.end_time and end_time > break_time.start_time:
                            raise ValueError('Tanlangan vaqt tanaffus vaqtiga to‘g‘ri keladi.')
                    overlap = Appointment.objects.filter(
                        barber=barber, appointment_date=selected_date
                    ).exclude(status__in=[Appointment.Status.CANCELLED, Appointment.Status.REJECTED]).filter(
                        start_time__lt=end_time, end_time__gt=start_time
                    ).exists()
                    if overlap:
                        raise ValueError('Bu vaqt ayni paytda band qilindi.')
                    appointment = Appointment.objects.create(
                        customer=request.user, barber=barber, service=selected_service,
                        appointment_date=selected_date, start_time=start_time, end_time=end_time
                    )
            except ValueError as error:
                messages.error(request, str(error))
            else:
                messages.success(request, 'Navbat muvaffaqiyatli band qilindi.')
                return redirect('customer:appointment_detail', pk=appointment.pk)

    return render(request, 'customer/book.html', {
        'barber': barber, 'services': services, 'selected_service': selected_service,
        'selected_date': date_text, 'slots': slots,
    })


@login_required
@barber_only
def barber_dashboard(request):
    today = timezone.localdate()
    appointments = request.user.barber_appointments
    stats = {
        'today': appointments.filter(appointment_date=today).count(),
        'pending': appointments.filter(status=Appointment.Status.PENDING).count(),
        'confirmed': appointments.filter(status=Appointment.Status.CONFIRMED).count(),
        'completed': appointments.filter(status=Appointment.Status.COMPLETED).count(),
        'cancelled': appointments.filter(status=Appointment.Status.CANCELLED).count(),
    }
    recent = appointments.select_related('customer', 'service')[:8]
    return render(request, 'barber/dashboard.html', {'stats': stats, 'appointments': recent})


@login_required
@barber_only
def barber_profile(request):
    profile, _ = BarberProfile.objects.get_or_create(user=request.user)
    form = BarberProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profil ma’lumotlari saqlandi.')
        return redirect('barber:profile')
    return render(request, 'barber/profile.html', {'form': form})


@login_required
@barber_only
def barber_services(request):
    if request.method == 'POST':
        if 'delete' in request.POST:
            service = get_object_or_404(Service, pk=request.POST['delete'], barber=request.user)
            service.delete()
            messages.success(request, 'Xizmat o‘chirildi.')
            return redirect('barber:services')
        form = ServiceForm(request.POST)
        if form.is_valid():
            service = form.save(commit=False)
            service.barber = request.user
            service.save()
            messages.success(request, 'Xizmat qo‘shildi.')
            return redirect('barber:services')
    else:
        form = ServiceForm()
    services = request.user.services.all()
    return render(request, 'barber/services.html', {'services': services, 'form': form})


@login_required
@barber_only
def barber_schedule(request):
    hour_instance = None
    weekday = request.POST.get('weekday')
    if request.method == 'POST' and 'save_hours' in request.POST:
        hour_instance = WorkingHour.objects.filter(barber=request.user, weekday=weekday).first()
        hour_form = WorkingHourForm(request.POST, instance=hour_instance)
        if hour_form.is_valid():
            hour = hour_form.save(commit=False)
            hour.barber = request.user
            hour.save()
            messages.success(request, 'Ish jadvali saqlandi.')
            return redirect('barber:schedule')
    else:
        hour_form = WorkingHourForm()

    if request.method == 'POST' and 'save_break' in request.POST:
        break_form = BreakTimeForm(request.POST)
        if break_form.is_valid():
            break_time = break_form.save(commit=False)
            break_time.barber = request.user
            break_time.save()
            messages.success(request, 'Tanaffus qo‘shildi.')
            return redirect('barber:schedule')
    else:
        break_form = BreakTimeForm()

    return render(request, 'barber/schedule.html', {
        'hours': request.user.working_hours.all().order_by('weekday'),
        'breaks': request.user.break_times.all().order_by('weekday', 'start_time'),
        'hour_form': hour_form, 'break_form': break_form,
    })


@login_required
@barber_only
def barber_appointments(request):
    status = request.GET.get('status')
    appointments = request.user.barber_appointments.select_related('customer', 'service')
    if status:
        appointments = appointments.filter(status=status)
    return render(request, 'barber/appointments.html', {'appointments': appointments})


@login_required
@barber_only
def appointment_detail_barber(request, pk):
    appointment = get_object_or_404(Appointment.objects.select_related('customer', 'service'), pk=pk, barber=request.user)
    return render(request, 'barber/appointment_detail.html', {'appointment': appointment})


@login_required
@barber_only
@require_POST
def appointment_action(request, pk, action):
    appointment = get_object_or_404(Appointment, pk=pk, barber=request.user)
    allowed = {
        'confirm': Appointment.Status.CONFIRMED,
        'reject': Appointment.Status.REJECTED,
        'cancel': Appointment.Status.CANCELLED,
        'complete': Appointment.Status.COMPLETED,
    }
    if action not in allowed:
        raise PermissionDenied
    appointment.status = allowed[action]
    appointment.save(update_fields=['status'])
    messages.success(request, 'Navbat holati yangilandi.')
    return redirect('barber:appointments')


@login_required
@barber_only
def barber_customers(request):
    customers = User.objects.filter(
        customer_appointments__barber=request.user
    ).distinct().select_related('customer_profile')
    return render(request, 'barber/customers.html', {'customers': customers})
