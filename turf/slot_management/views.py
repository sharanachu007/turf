from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from authentication.models import Profile, Turf, TimeSlot

# Create your views here.

@login_required(login_url='login')
def manage_slots(request):
    if not Profile.objects.filter(user=request.user, role='owner').exists():
        return redirect('dashboard')

    return render(request, 'manage_slots.html')

@login_required(login_url='login')
def view_slots(request, turf_name):
    return render(request, 'view_slots.html', {
        'turf_name': turf_name
    })