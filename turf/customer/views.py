from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.contrib import messages
from authentication.models import Turf

# Create your views here.

@login_required(login_url='login')
def edit_profile(request):

    user = request.user

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()

        if not username or not email:
            return render(request, 'edit_profile.html', {
                'error': 'Username and email are required'
            })

        if User.objects.filter(
            username=username
        ).exclude(id=user.id).exists():

            return render(request, 'edit_profile.html', {
                'error': 'Username already exists'
            })

        user.username = username
        user.first_name = first_name
        user.last_name = last_name
        user.email = email

        try:
            user.full_clean()
            user.save()
        except ValidationError as e:
            user.refresh_from_db()
            return render(request, 'edit_profile.html', {
                'error': ' '.join(e.messages)
            })
        except IntegrityError:
            user.refresh_from_db()
            return render(request, 'edit_profile.html', {
                'error': 'Unable to save. Please try another username.'
            })

        messages.success(request, 'Profile updated successfully')

        return redirect('my_profile')

    return render(request, 'edit_profile.html')


@login_required(login_url='login')
def my_profile(request):
    return render(request, 'my_profile.html')

@login_required(login_url='login')
def browse_turfs(request):

    turfs = Turf.objects.filter(
        approval_status='approved',
        is_active=True
    ).order_by('-created_at')

    return render(request, 'browse_turfs.html', {
        'turfs': turfs
    })

@login_required(login_url='login')
def dashboard(request):
    return render(request, 'dashboard.html')

@login_required(login_url='login')
def weekend_challenge(request):
    return render(request, 'weekend_challenge.html')

@login_required(login_url='login')
def notifications(request):
    return render(request, 'notifications.html')