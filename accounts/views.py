from django.contrib.auth import authenticate, login, logout
from django.contrib.sites.shortcuts import get_current_site
from django.shortcuts import render, redirect
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.template.loader import render_to_string
from django.contrib.auth.tokens import default_token_generator
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .forms import UserRegistrationForm, LoginForm
from .models import CustomUser
from accounts.models import ActivityLog
from django.contrib.auth import get_user

def register_view(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.save()
            current_site = get_current_site(request)
            subject = "Activate Your Account"
            message = render_to_string('accounts/activation_email.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user),
            })
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])
            messages.success(request, "Please check your email to verify your account.")
            ActivityLog.objects.create(user=request.user, action=f"user with email:{user.email} is registered")
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})

def activate_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))# decoding user id
        user = CustomUser.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, "Your account is activated!")
        ActivityLog.objects.create(user=request.user, action=f"user with email {user.email} is activated")
        return redirect('login')
    else:
        messages.error(request, "Activation link is invalid!")
        return redirect('register')


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            
            ActivityLog.objects.create(user=request.user, action=f"user logged in with email: {user.email}")
            
            if user.is_employer:
                return redirect('employer_dashboard')
            elif user.is_seeker:
                return redirect('seeker_dashboard')
            else:
                return redirect('/')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    user = get_user(request)  
    if user.is_authenticated:
        ActivityLog.objects.create(user=user, action=f"User logged out: {user}")
    logout(request)
    return redirect('login')
