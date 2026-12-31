from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from authentication.models import Turf
from django.contrib import messages


@login_required(login_url='login')
def admin_dashboard(request):

    if not request.user.is_superuser:
        return redirect('dashboard')

    return render(request, 'admin_dashboard.html')

@login_required(login_url='login')
def admin_manage_turfs(request):

    if not request.user.is_superuser:
        return redirect('dashboard')

    turfs = Turf.objects.all().order_by('-created_at')

    return render(request, 'admin_manage_turfs.html', {
        'turfs': turfs
    })

@login_required(login_url='login')
@require_POST
def approve_turf(request, turf_id):

    if not request.user.is_superuser:
        return redirect('dashboard')

    turf = get_object_or_404(Turf, id=turf_id)

    turf.approval_status = 'approved'
    turf.is_active = True
    turf.save()

    messages.success(request, 'Turf approved successfully')

    return redirect('admin_manage_turfs')

@login_required(login_url='login')
@require_POST
def reject_turf(request, turf_id):

    if not request.user.is_superuser:
        return redirect('dashboard')

    turf = get_object_or_404(Turf, id=turf_id)

    turf.approval_status = 'rejected'
    turf.is_active = False
    turf.save()

    messages.success(request, 'Turf rejected successfully')

    return redirect('admin_manage_turfs')