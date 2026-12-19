from django.urls import path
from authentication.views import register, login_view, dashboard, logut_view

urlpatterns = [
    path('register/', register, name='register'), 
    path('login/', login_view, name='login'),
    path('dashboard/', dashboard, name='dashboard'),
    path('logout/', logout_view, name='logout'),
]
      