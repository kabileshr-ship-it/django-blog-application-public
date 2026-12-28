from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Profile

class UserLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs["placeholder"] = "Enter your username"
        self.fields["password"].widget.attrs["placeholder"] = "Enter your password"

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs["placeholder"] = "Choose a username"
        self.fields["email"].widget.attrs["placeholder"] = "Enter your email"
        self.fields["password1"].widget.attrs["placeholder"] = "Create a password"
        self.fields["password2"].widget.attrs["placeholder"] = "Confirm your password"

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["bio", "pronouns", "image"]
        widgets = {
            "bio": forms.Textarea(attrs={
                "placeholder": "Write a short bio",
                "rows": 4,
            }),
            "pronouns": forms.TextInput(attrs={
                "placeholder": "For example, they/them",
            }),
            "image": forms.ClearableFileInput(attrs={
                "accept": "image/*",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["image"].help_text = "Choose a profile picture to upload."