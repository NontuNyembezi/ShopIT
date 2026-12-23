from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
from django.contrib.auth.forms import AuthenticationForm


# UserCreationForm handles password validation and password hashing.
class RegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    # Allow users to choose their account type during registration.
    role = forms.ChoiceField(
        choices=[
            ("buyer", "Buyer"),
            ("vendor", "Vendor"),
        ],
        initial="buyer",
        label="Register as"
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name"
        ]


class LoginForm(AuthenticationForm):

    username = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(
            attrs={"autofocus": True}
        )
    )
