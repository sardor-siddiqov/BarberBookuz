from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, render
from django.contrib.auth import get_user_model
from appointments.models import Review
from .models import BarberProfile, Service

User = get_user_model()


def home(request):
    barbers = User.objects.filter(role=User.Role.BARBER).select_related('barber_profile').annotate(
        rating=Avg('barber_reviews__rating')
    )[:6]
    services = Service.objects.filter(
        is_active=True, barber__role=User.Role.BARBER
    ).select_related('barber').order_by('price')[:4]
    reviews = Review.objects.select_related('customer', 'barber').exclude(
        comment=''
    ).order_by('-created_at')[:3]
    return render(request, 'public/home.html', {
        'barbers': barbers, 'services': services, 'reviews': reviews,
    })


def about(request):
    return render(request, 'public/about.html')


def barber_list(request):
    barbers = User.objects.filter(role=User.Role.BARBER).select_related('barber_profile').annotate(
        rating=Avg('barber_reviews__rating')
    )
    return render(request, 'public/barber_list.html', {'barbers': barbers})


def search_barber(request):
    query = request.GET.get('q', '').strip().lstrip('@')
    barbers = User.objects.none()
    if query:
        barbers = User.objects.filter(role=User.Role.BARBER).filter(
            Q(username__icontains=query) | Q(first_name__icontains=query) | Q(last_name__icontains=query)
        ).select_related('barber_profile').annotate(rating=Avg('barber_reviews__rating'))
    return render(request, 'public/search.html', {'barbers': barbers, 'query': query})


def public_profile(request, username):
    username = username.lstrip('@')
    barber = get_object_or_404(User.objects.select_related('barber_profile').filter(role=User.Role.BARBER), username__iexact=username)
    services = barber.services.filter(is_active=True)
    reviews = barber.barber_reviews.select_related('customer').order_by('-created_at')
    return render(request, 'public/barber_profile.html', {
        'barber': barber, 'services': services, 'reviews': reviews,
        'rating': barber.barber_reviews.aggregate(value=Avg('rating'))['value'],
    })
