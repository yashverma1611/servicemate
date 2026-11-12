from django.db import models
from django.conf import settings

class ProviderProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='provider_profile')
    employee_id = models.CharField(max_length=20, unique=True, default='EMP-201')
    business_name = models.CharField(max_length=150)
    skill_category = models.CharField(max_length=100, default='Appliance Repair')
    bio = models.TextField(help_text="Detailed description of professional expertise and services offered.")
    experience_years = models.PositiveIntegerField(default=1)
    profile_image = models.ImageField(upload_to='profiles/', default='profiles/default_provider.png', blank=True)
    is_approved = models.BooleanField(default=True, help_text="Designates whether admin has approved this provider.")
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.0)
    active_queue_count = models.PositiveIntegerField(default=0, help_text="Current number of active/pending jobs")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.employee_id} - Queue: {self.active_queue_count})"

    def update_rating(self):
        """Calculates and updates provider average rating from completed reviews."""
        from reviews.models import Review
        reviews = Review.objects.filter(booking__assigned_employee=self)
        if reviews.exists():
            avg = reviews.aggregate(models.Avg('rating'))['rating__avg']
            self.average_rating = round(avg, 2)
            self.save()


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    icon_class = models.CharField(max_length=50, default='bi-tools', help_text="Bootstrap icon class")
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Service(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='services')
    title = models.CharField(max_length=150)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    promo_code = models.CharField(max_length=50, blank=True, null=True)
    offer_title = models.CharField(max_length=150, blank=True, null=True)
    duration_minutes = models.PositiveIntegerField(default=60)
    image = models.ImageField(upload_to='services/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def final_price(self):
        return max(0.0, float(self.price) - float(self.discount))

    def __str__(self):
        return f"{self.title} - ₹{self.price} (Offers: {self.offer_title})"
