"""
URL configuration for turf project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from authentication.views import  change_password, register, login_view, dashboard, logout_view, owner_dashboard, add_turf, manage_turf,manage_slots, admin_dashboard, browse_turfs,my_bookings, weekend_challenge, notifications, my_profile, view_slots,booking_confirmation,payment,booking_success,cancel_booking,edit_profile

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', login_view),
    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('dashboard/', dashboard, name='dashboard'),
    path('owner-dashboard/', owner_dashboard, name='owner_dashboard'),
    path('logout/', logout_view, name='logout'),
    path('add-turf/', add_turf, name='add_turf'),
    path('manage-turf/', manage_turf, name='manage_turf'),
    path('manage-slots/', manage_slots, name='manage_slots'),
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('browse-turfs/', browse_turfs, name='browse_turfs'),
    path('my-bookings/', my_bookings, name='my_bookings'),
    path('weekend-challenge/', weekend_challenge, name='weekend_challenge'),
    path('notifications/', notifications, name='notifications'),
    path('my-profile/', my_profile, name='my_profile'),
    path('view-slots/<str:turf_name>/', view_slots, name='view_slots'),
    path('booking-confirmation/', booking_confirmation, name='booking_confirmation'),
    path('payment/', payment, name='payment'),
    path('booking-success/', booking_success, name='booking_success'),
    path('cancel-booking/', cancel_booking, name='cancel_booking'),
    path('edit-profile/', edit_profile, name='edit_profile'),
    path('change-password/', change_password, name='change_password'),
]