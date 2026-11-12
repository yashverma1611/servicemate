from django.urls import path
from . import views

urlpatterns = [
    path('book/<int:service_id>/', views.create_booking_view, name='create_booking'),
    path('my-bookings/', views.customer_bookings_view, name='customer_bookings'),
    path('api/check-slots/<int:provider_id>/', views.check_slots_api, name='check_slots_api'),
    path('update-status/<int:booking_id>/', views.update_status_view, name='update_booking_status'),
]
