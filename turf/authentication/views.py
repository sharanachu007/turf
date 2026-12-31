from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout as auth_logout
from .models import Profile
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash



def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')


        role = request.POST.get('role')

        if role not in ['user', 'owner']:
         return render(request, 'register.html',
                  {'error': 'Please select a valid role'})
        

        if password != confirm_password:
            return render(request, 'register.html',
                          {'error': 'Passwords do not match'})
        

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html',
                          {'error': 'Username already exists'})

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        Profile.objects.create(user=user, role=role)

        if role == 'owner':
         auth_login(request, user)
         return redirect('add_turf')

        return redirect('login')

      

    return render(request, 'register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username,
                            password=password)

        if user is not None:
            auth_login(request, user)

            if user.is_superuser:
                 return redirect('admin_dashboard')

            if Profile.objects.filter(user=user, role='owner').exists():
                return redirect('owner_dashboard')

            return redirect('dashboard')

        else:
            return render(request, 'login.html',
                          {'error': 'Invalid username or password'})

    return render(request, 'login.html')

@login_required(login_url='login')
def dashboard(request):
    return render(request, 'dashboard.html')

def logout_view(request):
    if request.method == 'POST':
        auth_logout(request)
    return redirect('login')

@login_required(login_url='login')
def owner_dashboard(request):
    if not Profile.objects.filter(
        user=request.user, role='owner'
    ).exists():
        return redirect('dashboard')

    return render(request, 'owner_dashboard.html')

@login_required(login_url='login')
def add_turf(request):
    if not Profile.objects.filter(user=request.user, role='owner').exists():
        return redirect('dashboard')

    return render(request, 'add_turf.html')


@login_required(login_url='login')
def manage_turf(request):
    if not Profile.objects.filter(user=request.user, role='owner').exists():
        return redirect('dashboard')

    return render(request, 'manage_turf.html')


@login_required(login_url='login')
def manage_slots(request):
    if not Profile.objects.filter(user=request.user, role='owner').exists():
        return redirect('dashboard')

    return render(request, 'manage_slots.html')

@login_required(login_url='login')
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    return render(request, 'admin_dashboard.html')

@login_required(login_url='login')
def browse_turfs(request):
    return render(request, 'browse_turfs.html')

@login_required(login_url='login')
def my_bookings(request):
    return render(request, 'my_bookings.html')

@login_required(login_url='login')
def weekend_challenge(request):
    return render(request, 'weekend_challenge.html')

@login_required(login_url='login')
def notifications(request):
    return render(request, 'notifications.html')

@login_required(login_url='login')
def my_profile(request):
    return render(request, 'my_profile.html')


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
def change_password(request):

    if request.method == 'POST':

        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():

            user = form.save()

            update_session_auth_hash(request, user)

            messages.success(request, 'Password changed successfully')

            return redirect('my_profile')

    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'change_password.html', {
        'form': form
    })


@login_required(login_url='login')
def view_slots(request, turf_name):
    return render(request, 'view_slots.html', {
        'turf_name': turf_name
    })

@login_required(login_url='login')
def booking_confirmation(request):

    if request.method == 'POST':

        turf_name = request.POST.get('turf_name')
        booking_date = request.POST.get('booking_date')
        time_slot = request.POST.get('time_slot')

        prices = {
            'Green Arena': 1000,
            'Sports Hub': 1500,
            'Goal Arena': 1200
        }

        if turf_name not in prices or not booking_date or not time_slot:
            return redirect('browse_turfs')

        amount = prices[turf_name]

        return render(request, 'booking_confirmation.html', {
            'turf_name': turf_name,
            'booking_date': booking_date,
            'time_slot': time_slot,
            'amount': amount
        })

    return redirect('browse_turfs')

@login_required(login_url='login')
def payment(request):
    if request.method == 'POST':

        turf_name = request.POST.get('turf_name')
        booking_date = request.POST.get('booking_date')
        time_slot = request.POST.get('time_slot')

        prices = {
            'Green Arena': 1000,
            'Sports Hub': 1500,
            'Goal Arena': 1200
        }

        if turf_name not in prices or not booking_date or not time_slot:
            return redirect('browse_turfs')

        amount = prices[turf_name]

        return render(request, 'payment.html', {
            'turf_name': turf_name,
            'booking_date': booking_date,
            'time_slot': time_slot,
            'amount': amount
        })

    return redirect('browse_turfs')

@login_required(login_url='login')
def booking_success(request):

    if request.method == 'POST':

        turf_name = request.POST.get('turf_name')
        booking_date = request.POST.get('booking_date')
        time_slot = request.POST.get('time_slot')
        method = request.POST.get('method')

        prices = {
            'Green Arena': 1000,
            'Sports Hub': 1500,
            'Goal Arena': 1200
        }

        if turf_name not in prices or not booking_date or not time_slot:
            return redirect('browse_turfs')

        if method not in ['UPI', 'Card', 'Net Banking']:
            return redirect('browse_turfs')

        amount = prices[turf_name]

        return render(request, 'booking_success.html', {
            'turf_name': turf_name,
            'booking_date': booking_date,
            'time_slot': time_slot,
            'method': method,
            'amount': amount
        })

    return redirect('browse_turfs')

@login_required(login_url='login')
def cancel_booking(request):
    return render(request, 'cancel_booking.html')