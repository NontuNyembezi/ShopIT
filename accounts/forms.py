"""Define the registration and login forms for the accounts application."""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
from django.contrib.auth.forms import AuthenticationForm


# UserCreationForm handles password validation and password hashing.
class RegistrationForm(UserCreationForm):
    """Collect and validate the information required to register a user.

    Extends Django's UserCreationForm and adds an email address and account
    role selection. Users can register as either buyers or vendors.
    """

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
        """Specify the user model and fields included
        in the registration form."""

        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name"
        ]


class LoginForm(AuthenticationForm):
    """Provide an email-based login form using Django authentication.

    Replaces the default username input with an email address input while
    retaining Django's built-in authentication and validation behaviour.
    """

    username = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(
            attrs={"autofocus": True}
        )
    )
