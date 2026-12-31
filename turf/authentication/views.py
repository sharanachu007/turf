
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout as auth_logout
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .models import Profile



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



def logout_view(request):
    if request.method == 'POST':
        auth_logout(request)
    return redirect('login')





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




