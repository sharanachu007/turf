from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

# Create your views here.
@login_required(login_url='login')
def my_bookings(request):
    return render(request, 'my_bookings.html')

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