from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from bookings.models import Booking
from .models import Review

@login_required
def submit_review_view(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, customer=request.user)

    if booking.status != Booking.Status.COMPLETED:
        messages.error(request, "You can only review services after completion.")
        return redirect('customer_bookings')

    if hasattr(booking, 'review'):
        messages.info(request, "You have already reviewed this service.")
        return redirect('customer_bookings')

    if request.method == 'POST':
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '').strip()

        if not comment:
            messages.error(request, "Review comment cannot be empty.")
            return render(request, 'reviews/submit_review.html', {'booking': booking})

        review = Review(booking=booking, rating=rating, comment=comment)
        review.save()
        messages.success(request, "Thank you! Your verified review has been posted.")
        return redirect('customer_bookings')

    return render(request, 'reviews/submit_review.html', {'booking': booking})
