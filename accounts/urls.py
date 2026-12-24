"""Define URL routes for account registration, authentication
and password management."""

from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from . import views
from .forms import LoginForm


urlpatterns = [
    # Display the user registration form and process new registrations.
    path(
        "register/",
        views.register,
        name="register"
    ),

    # Authenticate users using their email address and password.
    path(
        "login/",
        views.CustomLoginView.as_view(
            template_name="accounts/login.html",
            authentication_form=LoginForm
        ),
        name="login"
    ),

    # Log out the currently authenticated user.
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    # Allow an authenticated buyer to upgrade their account to vendor status.
    path(
        "become-vendor/",
        views.become_vendor,
        name="become_vendor"
    ),

    # Display the password reset form and send a password reset email.
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="accounts/password_reset_form.html",
            email_template_name="accounts/password_reset_email.txt",
            subject_template_name="accounts/password_reset_subject.txt",
            success_url=reverse_lazy("password_reset_done")
        ),
        name="password_reset"
    ),

    # Display confirmation that the password reset email was requested.
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="accounts/password_reset_done.html"
        ),
        name="password_reset_done"
    ),

    # Validate the password reset link and display the new password form.
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="accounts/password_reset_confirm.html",
            post_reset_login=False
        ),
        name="password_reset_confirm"
    ),

    # Display confirmation that the password has been reset successfully.
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="accounts/password_reset_complete.html"
        ),
        name="password_reset_complete"
    ),
]
