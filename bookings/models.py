import uuid
import random
from django.db import models
from django.conf import settings
from services.models import Service, ProviderProfile
from accounts.models import Address

def generate_6digit_otp():
    return str(random.randint(100000, 999999))

def generate_invoice_number():
    return f"INV-SM-2026-{random.randint(1000, 9999)}"

class TimeSlot(models.Model):
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='timeslots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)

    class Meta:
        unique_together = ('provider', 'date', 'start_time')
        ordering = ['date', 'start_time']

    def __str__(self):
        status = "BOOKED" if self.is_booked else "AVAILABLE"
        return f"{self.date} [{self.start_time.strftime('%I:%M %p')} - {self.end_time.strftime('%I:%M %p')}] - {status}"


class Booking(models.Model):
    class Status(models.TextChoices):
        ASSIGNED = 'ASSIGNED', 'Assigned / Arrived'
        IN_PROGRESS = 'IN_PROGRESS', 'Work in Progress (OTP Verified)'
        COMPLETED = 'COMPLETED', 'Service Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    booking_id = models.CharField(max_length=36, unique=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='bookings')
    
    # Smart Auto-Assigned Technician (Requirement 3: Least-Queue algorithm)
    assigned_employee = models.ForeignKey(ProviderProfile, on_delete=models.SET_NULL, null=True, related_name='assigned_bookings')
    
    timeslot = models.OneToOneField(TimeSlot, on_delete=models.SET_NULL, null=True, blank=True, related_name='booking')
    address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ASSIGNED)
    
    # Financial fields
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Security 6-Digit Work Start OTP (Requirement 5)
    start_otp = models.CharField(max_length=6, default=generate_6digit_otp)
    is_otp_verified = models.BooleanField(default=False)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Tax Invoice metadata (Requirement 7)
    invoice_number = models.CharField(max_length=30, unique=True, default=generate_invoice_number)
    
    notes = models.TextField(blank=True, help_text="Special instructions for the technician.")
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def auto_assign_least_queue_technician(cls, service_category):
        """
        Dispatches booking to the technician with the lowest active workload queue.
        """
        technicians = ProviderProfile.objects.filter(is_approved=True)
        # Prefer matching category
        cat_match = technicians.filter(skill_category__icontains=service_category)
        candidates = cat_match if cat_match.exists() else technicians

        # Order by active queue count ascending, then by rating descending
        assigned = candidates.order_by('active_queue_count', '-average_rating').first()
        if assigned:
            assigned.active_queue_count += 1
            assigned.save(update_fields=['active_queue_count'])
        return assigned

    def verify_and_start_work(self, entered_otp):
        """Validates customer 6-digit OTP to start service."""
        from django.utils import timezone
        if entered_otp.strip() == self.start_otp:
            self.is_otp_verified = True
            self.status = self.Status.IN_PROGRESS
            self.started_at = timezone.now()
            self.save()
            return True
        return False

    def mark_completed(self):
        """Marks service as completed and decrements technician queue."""
        from django.utils import timezone
        self.status = self.Status.COMPLETED
        self.completed_at = timezone.now()
        self.save()
        if self.assigned_employee and self.assigned_employee.active_queue_count > 0:
            self.assigned_employee.active_queue_count -= 1
            self.assigned_employee.save(update_fields=['active_queue_count'])

    def __str__(self):
        return f"Booking #{self.booking_id[:8]} - {self.service.title} ({self.status}) -> {self.assigned_employee}"
