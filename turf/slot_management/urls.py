from django.urls import path
from . import views

urlpatterns = [
    path('manage-slots/', views.manage_slots, name='manage_slots'),
    path('view-slots/<str:turf_name>/', views.view_slots, name='view_slots'),
]