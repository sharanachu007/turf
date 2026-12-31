from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from authentication.models import Profile, Turf, TimeSlot
from django.contrib import messages
from datetime import datetime, timedelta, date
from decimal import Decimal, InvalidOperation
from django.db import transaction
from django.utils.dateparse import parse_time
from django.core.exceptions import ValidationError
from slot_management.services import generate_slots

# Create your views here.

@login_required(login_url='login')
def owner_dashboard(request):
    if not Profile.objects.filter(
        user=request.user, role='owner'
    ).exists():
        return redirect('dashboard')

    return render(request, 'owner_dashboard.html')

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
                request.POST.get('slot_duration', 60)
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

            if not name or not location:
                raise ValueError('Enter turf name and location')

            if sport not in ['Football', 'Cricket', 'Badminton']:
                raise ValueError('Select a valid sport')

            if not price.is_finite() or price <= 0:
                raise ValueError('Enter a valid price')

            if not opening_time or not closing_time:
                raise ValueError('Enter valid operating hours')

            if opening_time == closing_time:
                raise ValueError(
                    'Opening and closing times cannot be equal'
                )

            if slot_duration not in [30, 60, 120]:
                raise ValueError('Invalid slot duration')

            peak_fields = [
                peak_start_time is not None,
                peak_end_time is not None,
                peak_price is not None
            ]

            if any(peak_fields) and not all(peak_fields):
                raise ValueError('Complete all peak hour fields')

            if peak_price is not None:
                if not peak_price.is_finite() or peak_price <= 0:
                    raise ValueError('Enter a valid peak price')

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

                generate_slots(turf)

            messages.success(
                request,
                'Turf added successfully. Waiting for admin approval.'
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