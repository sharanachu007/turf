from datetime import datetime, timedelta, date
from decimal import Decimal, InvalidOperation
from django.utils.dateparse import parse_time
from django.db import transaction
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout as auth_logout
from .models import Profile, Turf, TimeSlot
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
@login_required(login_url='login')
def add_turf(request):

    if not Profile.objects.filter(
        user=request.user, role='owner'
    ).exists():
        return redirect('dashboard')

    if request.method == 'POST':

        try:

            name = request.POST.get('name', '').strip()
            location = request.POST.get('location', '').strip()
            sport = request.POST.get('sport')
            description = request.POST.get('description', '')

            price = Decimal(request.POST.get('price', ''))

            opening_time = parse_time(
                request.POST.get('opening_time', '')
            )

            closing_time = parse_time(
                request.POST.get('closing_time', '')
            )

            slot_duration = int(
                request.POST.get('slot_duration', '60')
            )

            peak_start_time = parse_time(
                request.POST.get('peak_start_time', '')
            )

            peak_end_time = parse_time(
                request.POST.get('peak_end_time', '')
            )

            peak_price_value = request.POST.get('peak_price', '')

            peak_price = (
                Decimal(peak_price_value)
                if peak_price_value else None
            )

            # Validate turf details

            if not name or not location:
                raise ValueError('Enter turf name and location')

            if sport not in ['Football', 'Cricket', 'Badminton']:
                raise ValueError('Select a valid sport')

            if not price.is_finite() or price < 1:
                raise ValueError('Enter a valid normal price')

            if slot_duration not in [30, 60, 120]:
                raise ValueError('Invalid slot duration')

            if not opening_time or not closing_time:
                raise ValueError('Enter valid opening and closing times')

            if opening_time == closing_time:
                raise ValueError('Opening and closing times cannot be equal')

            # Convert times into datetime values

            start = datetime.combine(date.today(), opening_time)
            end = datetime.combine(date.today(), closing_time)

            # Support overnight turfs

            if end < start:
                end += timedelta(days=1)

            duration = timedelta(minutes=slot_duration)

            if (end - start) % duration:
                raise ValueError(
                    'Operating hours must match the selected slot duration'
                )

            # Validate optional peak-hour pricing

            peak_fields = [
                peak_start_time is not None,
                peak_end_time is not None,
                peak_price is not None
            ]

            peak_start = None
            peak_end = None

            if any(peak_fields):

                if not all(peak_fields):
                    raise ValueError('Complete all peak-hour fields')

                if not peak_price.is_finite() or peak_price < 1:
                    raise ValueError('Enter a valid peak price')

                peak_start = datetime.combine(
                    date.today(), peak_start_time
                )

                peak_end = datetime.combine(
                    date.today(), peak_end_time
                )

                if peak_start < start:
                    peak_start += timedelta(days=1)

                if peak_end <= peak_start:
                    peak_end += timedelta(days=1)

                if not start <= peak_start < peak_end <= end:
                    raise ValueError(
                        'Peak hours must be within operating hours'
                    )

                if (
                    (peak_start - start) % duration
                    or (peak_end - start) % duration
                ):
                    raise ValueError(
                        'Peak timings must match slot boundaries'
                    )

            # Save turf and generate slots together

            with transaction.atomic():

                turf = Turf(
                    owner=request.user,
                    name=name,
                    location=location,
                    sport=sport,
                    description=description,
                    price=price,
                    opening_time=opening_time,
                    closing_time=closing_time,
                    slot_duration=slot_duration,
                    peak_start_time=peak_start_time,
                    peak_end_time=peak_end_time,
                    peak_price=peak_price,
                    approval_status='pending',
                    is_active=False
                )

                turf.full_clean()
                turf.save()

                current_time = start

                while current_time + duration <= end:

                    next_time = current_time + duration

                    is_peak = (
                        peak_start is not None
                        and peak_start <= current_time < peak_end
                    )

                    hourly_price = (
                        peak_price if is_peak else price
                    )

                    slot_price = (
                        hourly_price * Decimal(slot_duration)
                        / Decimal(60)
                    ).quantize(Decimal('0.01'))

                    slot = TimeSlot(
                        turf=turf,
                        start_time=current_time.time(),
                        end_time=next_time.time(),
                        price=slot_price,
                        is_peak=is_peak,
                        is_active=True
                    )

                    slot.full_clean()
                    slot.save()

                    current_time = next_time

            messages.success(
                request,
                'Turf and time slots added successfully. '
                'Waiting for admin approval.'
            )

            return redirect('add_turf')

        except (ValueError, InvalidOperation, ValidationError) as e:

            return render(request, 'add_turf.html', {
                'error': str(e)
            })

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