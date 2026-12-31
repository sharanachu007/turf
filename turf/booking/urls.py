from django.urls import path
from . import views

urlpatterns = [
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('booking-confirmation/', views.booking_confirmation, name='booking_confirmation'),
    path('booking-success/', views.booking_success, name='booking_success'),
    path('cancel-booking/', views.cancel_booking, name='cancel_booking'),
]