from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from bookings.models import Booking

class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.rating}★ Review for {self.booking.service.title}"

    def save(self, *args, **kwargs):
        # Enforce that review can only be submitted for completed bookings
        if self.booking.status != Booking.Status.COMPLETED:
            raise ValueError("Reviews can only be submitted after service completion.")
        super().save(*args, **kwargs)
        # Trigger recalculation of provider's aggregate rating
        self.booking.service.provider.update_rating()
