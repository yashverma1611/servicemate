from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.contrib import messages
from .models import Booking, TimeSlot
from services.models import Service
from accounts.models import Address

@login_required
def create_booking_view(request, service_id):
    """Processes booking submission using atomic transaction to eliminate double-booking."""
    service = get_object_or_404(Service, id=service_id, is_active=True)

    if request.method == 'POST':
        timeslot_id = request.POST.get('timeslot_id')
        address_id = request.POST.get('address_id')
        notes = request.POST.get('notes', '')

        if not timeslot_id:
            messages.error(request, "Please select an available time slot.")
            return redirect('service_detail', service_id=service.id)

        try:
            with transaction.atomic():
                # select_for_update() locks the database row until the transaction commits
                slot = TimeSlot.objects.select_for_update().filter(id=timeslot_id, is_booked=False).first()
                if not slot:
                    messages.error(request, "This time slot was just reserved by another customer. Please choose another.")
                    return redirect('service_detail', service_id=service.id)

                address = None
                if address_id:
                    address = Address.objects.filter(id=address_id, user=request.user).first()

                booking = Booking.objects.create(
                    customer=request.user,
                    service=service,
                    timeslot=slot,
                    address=address,
                    total_price=service.price,
                    notes=notes,
                    status=Booking.Status.PENDING
                )

                # Mark slot booked atomically
                slot.is_booked = True
                slot.save()

                messages.success(request, f"Booking request #{booking.booking_id[:8]} placed successfully!")
                return redirect('customer_bookings')

        except Exception as e:
            messages.error(request, f"Booking failed due to conflict: {e}")
            return redirect('service_detail', service_id=service.id)

    return redirect('service_detail', service_id=service.id)


def check_slots_api(request, provider_id):
    """AJAX endpoint for real-time slot checking without page reload."""
    date_str = request.GET.get('date')
    if not date_str:
        return JsonResponse({'error': 'Missing date parameter'}, status=400)

    slots = TimeSlot.objects.filter(
        provider_id=provider_id,
        date=date_str,
        is_booked=False
    ).values('id', 'start_time', 'end_time')

    formatted = []
    for s in slots:
        formatted.append({
            'id': s['id'],
            'time_label': f"{s['start_time'].strftime('%I:%M %p')} - {s['end_time'].strftime('%I:%M %p')}"
        })

    return JsonResponse({'slots': formatted})


@login_required
def customer_bookings_view(request):
    bookings = Booking.objects.filter(customer=request.user).select_related(
        'service', 'service__category', 'service__provider', 'timeslot'
    ).order_by('-created_at')

    return render(request, 'bookings/customer_bookings.html', {'bookings': bookings})


@login_required
def update_status_view(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    # Must be provider of the service or platform admin
    if booking.service.provider.user != request.user and not request.user.is_superuser:
        messages.error(request, "Unauthorized to change booking status.")
        return redirect('home')

    new_status = request.POST.get('status')
    if new_status in Booking.Status.values:
        booking.status = new_status
        booking.save()
        messages.success(request, f"Booking #{booking.booking_id[:8]} updated to {new_status}!")

    return redirect('provider_dashboard')
