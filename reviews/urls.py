from django.urls import path
from . import views

urlpatterns = [
    path('submit/<int:booking_id>/', views.submit_review_view, name='submit_review'),
]
