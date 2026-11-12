from functools import wraps
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from .models import Category, Service, ProviderProfile

def provider_required(view_func):
    """Restricts access exclusively to verified, approved service providers."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_provider():
            raise PermissionDenied("Access restricted to registered service providers.")
        if not hasattr(request.user, 'provider_profile') or not request.user.provider_profile.is_approved:
            messages.warning(request, "Your provider account is pending administrative verification.")
            return render(request, 'services/pending_approval.html')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def home_view(request):
    categories = Category.objects.filter(is_active=True)
    query = request.GET.get('q', '').strip()
    cat_slug = request.GET.get('category', '').strip()

    services = Service.objects.filter(is_active=True, provider__is_approved=True)

    if query:
        services = services.filter(title__icontains=query) | services.filter(description__icontains=query)

    if cat_slug:
        services = services.filter(category__slug=cat_slug)

    services = services.select_related('category', 'provider').order_by('-created_at')

    return render(request, 'services/home.html', {
        'categories': categories,
        'services': services,
        'query': query,
        'selected_cat': cat_slug
    })


def service_detail_view(request, service_id):
    service = get_object_or_404(
        Service.objects.select_related('category', 'provider'),
        id=service_id,
        is_active=True
    )
    from bookings.models import TimeSlot
    available_slots = TimeSlot.objects.filter(provider=service.provider, is_booked=False).order_by('date', 'start_time')
    reviews = service.provider.user.saved_addresses.none()
    from reviews.models import Review
    provider_reviews = Review.objects.filter(booking__service__provider=service.provider).order_by('-created_at')

    addresses = request.user.saved_addresses.all() if request.user.is_authenticated else []

    return render(request, 'services/service_detail.html', {
        'service': service,
        'slots': available_slots,
        'reviews': provider_reviews,
        'addresses': addresses
    })


@provider_required
def provider_dashboard_view(request):
    profile = request.user.provider_profile
    from bookings.models import Booking, TimeSlot
    all_bookings = Booking.objects.filter(service__provider=profile).select_related('customer', 'service', 'timeslot').order_by('-created_at')
    
    total_completed = all_bookings.filter(status=Booking.Status.COMPLETED).count()
    total_earnings = sum([b.total_price for b in all_bookings.filter(status=Booking.Status.COMPLETED)])

    my_slots = TimeSlot.objects.filter(provider=profile).order_by('date', 'start_time')
    my_services = Service.objects.filter(provider=profile)

    return render(request, 'services/provider_dashboard.html', {
        'profile': profile,
        'bookings': all_bookings,
        'total_completed': total_completed,
        'total_earnings': total_earnings,
        'slots': my_slots,
        'services': my_services
    })
