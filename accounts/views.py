
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import HttpResponseForbidden

from .forms import RegistrationForm, ProfileForm
from .models import User


# REGISTER
def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.role = User.Role.USER
            user.save()

            messages.success(
                request,
                "Account created successfully! Please log in."
            )
            return redirect('login')
    else:
        form = RegistrationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# LOGIN
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = AuthenticationForm(
        request,
        data=request.POST or None
    )

    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('dashboard')

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


# LOGOUT
@login_required
@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('login')


# DASHBOARD REDIRECT
@login_required
def dashboard(request):
    if request.user.role == User.Role.ADMIN:
        return redirect('admin_dashboard')

    return redirect('user_dashboard')


# USER DASHBOARD
@login_required
def user_dashboard(request):
    if request.user.role != User.Role.USER:
        return HttpResponseForbidden("Access denied.")

    return render(request, 'accounts/user_dashboard.html')


# ADMIN DASHBOARD
@login_required
def admin_dashboard(request):
    if request.user.role != User.Role.ADMIN:
        return HttpResponseForbidden("Access denied.")

    return render(request, 'accounts/admin_dashboard.html')


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Profile updated successfully!"
            )
            return redirect('profile')

    else:
        form = ProfileForm(instance=request.user)

    return render(
        request,
        'accounts/profile.html',
        {'form': form}
    )
