from django.urls import path
from . import views

urlpatterns = [

    path('admin-dashboard/',
         views.admin_dashboard,
         name='admin_dashboard'),

    path('admin-manage-turfs/',
         views.admin_manage_turfs,
         name='admin_manage_turfs'),

    path('approve-turf/<int:turf_id>/',
         views.approve_turf,
         name='approve_turf'),

    path('reject-turf/<int:turf_id>/',
         views.reject_turf,
         name='reject_turf'),
]