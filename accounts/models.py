from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    class Role(models.TextChoices):
        CUSTOMER = 'CUSTOMER', 'Customer'
        PROVIDER = 'PROVIDER', 'Service Provider'
        ADMIN = 'ADMIN', 'Administrator'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER)
    phone_number = models.CharField(max_length=15, blank=True)
    city = models.CharField(max_length=100, default='Lucknow')
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_provider(self):
        return self.role == self.Role.PROVIDER

    def is_customer(self):
        return self.role == self.Role.CUSTOMER

    def is_platform_admin(self):
        return self.role == self.Role.ADMIN or self.is_superuser


class Address(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='saved_addresses')
    street_address = models.CharField(max_length=255)
    area = models.CharField(max_length=100)
    city = models.CharField(max_length=100, default='Lucknow')
    pincode = models.CharField(max_length=10)
    is_default = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.street_address}, {self.area}, {self.city} - {self.pincode}"
