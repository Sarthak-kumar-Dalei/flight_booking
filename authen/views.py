from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import RegisterForm


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created. Ready for take off!')
            return redirect('base:home')
    else:
        form = RegisterForm()
    return render(request, 'authen/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, 'Welcome back, ' + form.get_user().username + '!')
            # go back to the page the user wanted (for example the booking page)
            next_url = request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts=None):
                return redirect(next_url)
            return redirect('base:home')
    else:
        form = AuthenticationForm()
    return render(request, 'authen/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.success(request, 'You are logged out.')
    return redirect('base:home')
