from django.urls import path
from . import views

urlpatterns = [
    path('owner-dashboard/', views.owner_dashboard, name='owner_dashboard'),
    path('add-turf/', views.add_turf, name='add_turf'),
    path('manage-turf/', views.manage_turf, name='manage_turf'),
]