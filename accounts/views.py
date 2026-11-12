from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CustomUser, Address

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.form_or_body = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        role = request.POST.get('role', 'CUSTOMER')
        phone = request.POST.get('phone', '')
        city = request.POST.get('city', 'Lucknow')

        if not username or not email or not password:
            messages.error(request, "Username, email, and password are required.")
            return render(request, 'accounts/register.html')

        if CustomUser.objects.filter(username=username).exists():
            messages.warning(request, "Username already taken.")
            return render(request, 'accounts/register.html')

        if CustomUser.objects.filter(email=email).exists():
            messages.warning(request, "Email already registered.")
            return render(request, 'accounts/register.html')

        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role,
            phone_number=phone,
            city=city
        )

        if role == CustomUser.Role.PROVIDER:
            from services.models import ProviderProfile
            business_name = request.POST.get('business_name', f"{username}'s Services")
            bio = request.POST.get('bio', 'Certified local technician with verified background.')
            exp = int(request.POST.get('experience', 2))
            ProviderProfile.objects.create(
                user=user,
                business_name=business_name,
                bio=bio,
                experience_years=exp,
                is_approved=False
            )
            messages.info(request, "Provider account registered! It is pending administrator verification.")
            return redirect('login')

        login(request, user)
        messages.success(request, f"Welcome to ServiceMate, {username}!")
        return redirect('home')

    return render(request, 'accounts/register.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        identifier = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Check by email or username
        user_obj = None
        if '@' in identifier:
            user_obj = CustomUser.objects.filter(email=identifier.lower()).first()
            if user_obj:
                identifier = user_obj.username

        user = authenticate(request, username=identifier, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            if user.is_provider():
                return redirect('provider_dashboard')
            return redirect('home')

        messages.error(request, "Invalid username/email or password.")

    return render(request, 'accounts/login.html')


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out securely.")
    return redirect('home')


@login_required
def profile_view(request):
    addresses = request.user.saved_addresses.all()
    if request.method == 'POST':
        street = request.POST.get('street', '')
        area = request.POST.get('area', '')
        pincode = request.POST.get('pincode', '')
        if street and area and pincode:
            Address.objects.create(
                user=request.user,
                street_address=street,
                area=area,
                city=request.user.city,
                pincode=pincode,
                is_default=not addresses.exists()
            )
            messages.success(request, "Service address saved successfully!")
            return redirect('profile')

    return render(request, 'accounts/profile.html', {'addresses': addresses})
