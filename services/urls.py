from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('services/<int:service_id>/', views.service_detail_view, name='service_detail'),
    path('provider/dashboard/', views.provider_dashboard_view, name='provider_dashboard'),
]
