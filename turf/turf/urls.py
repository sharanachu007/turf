from django.contrib import admin
from django.urls import path, include

urlpatterns = [

    path('admin/', admin.site.urls),

    path('', include('authentication.urls')),

    path('', include('customer.urls')),

    path('', include('Turf_management.urls')),

    path('', include('slot_management.urls')),

    path('', include('booking.urls')),

    path('', include('payment.urls')),

    path('', include('admin_management.urls')),

    path('', include('reviews.urls')),

    path('', include('report_analysis.urls')),

]