from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib import messages

def index(request):
    return render(request, 'login/backend-login.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Authenticate user
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_staff:  # Ensure user is a staff or admin
                login(request, user)
                return HttpResponseRedirect(reverse('dashboard:theatre-manager-view'))
            else:
                messages.error(request, "You are not authorized to access this dashboard.")
        else:
            messages.error(request, "Invalid username or password.")

        return redirect('login:user_login')  # Reload login page with message
    else:
        return render(request, 'login/backend-login.html')

@login_required
def user_logout(request):
    logout(request)
    return HttpResponseRedirect(reverse('login:main/index'))
