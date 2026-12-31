from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('browse-turfs/', views.browse_turfs, name='browse_turfs'),
    path('weekend-challenge/', views.weekend_challenge, name='weekend_challenge'),
    path('notifications/', views.notifications, name='notifications'),
    path('my-profile/', views.my_profile, name='my_profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
]