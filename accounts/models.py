"""Define the custom user model for the accounts application."""

from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Represent a ShopIT user who authenticates using a unique email address.

    The model inherits Django's standard user fields and authentication
    functionality while making the email address unique.
    """

    email = models.EmailField(unique=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]
