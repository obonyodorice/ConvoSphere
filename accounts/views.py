from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone
from .models import User

def register(request):
    if request.method == 'POST':
        # Handle registration
        pass
    return render(request, 'accounts/register.html')

def user_login(request):
    if request.method == 'POST':
        # Handle login and set is_online=True
        pass
    return render(request, 'accounts/login.html')

@login_required
def user_logout(request):
    request.user.is_online = False
    request.user.last_seen = timezone.now()
    request.user.save()
    logout(request)
    return redirect('home')

@login_required
def profile(request, username):
    user = User.objects.get(username=username)
    return render(request, 'accounts/profile.html', {'profile_user': user})
