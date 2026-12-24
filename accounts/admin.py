"""Configure the custom user model in the Django admin interface."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Customise the display and management of ShopIT user accounts.

    Extends Django's UserAdmin to display, sort and search users by email
    address, and to specify the fields required when creating a user.
    """

    list_display = (
        "email",
        "username",
        "first_name",
        "last_name",
        "is_staff"
    )

    ordering = ("email",)

    search_fields = ("email", "username")

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "username",
                    "password1",
                    "password2"
                )
            }
        ),
    )
