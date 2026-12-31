from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

# Create your views here.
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


