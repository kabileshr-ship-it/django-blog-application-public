from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import ProfileForm, UserRegisterForm
from .models import Profile

# Create your views here.

def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            username = form.cleaned_data.get('username')
            messages.success(request, f"Account was created for: {username}!")
            return redirect("login")

    else:
        form = UserRegisterForm()

    return render(request, "users/register.html", {"form":form})
    
@login_required
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, "users/profile.html", {
        "profile": profile,
        "profile_user": request.user,
    })


@login_required
def edit_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile was updated.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile)

    return render(request, "users/profile_edit.html", {"form": form})


@login_required
def user_profile(request, username):
    user_model = get_user_model()
    profile_user = get_object_or_404(user_model, username=username)
    profile, _ = Profile.objects.get_or_create(user=profile_user)

    return render(request, "users/profile.html", {
        "profile": profile,
        "profile_user": profile_user,
    })