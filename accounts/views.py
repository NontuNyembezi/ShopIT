"""Handle user registration, login behaviour and vendor account upgrades."""

from django.shortcuts import render, redirect
from .forms import RegistrationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.views.decorators.http import require_POST
from django.contrib.auth.views import LoginView
from django.urls import reverse


class CustomLoginView(LoginView):
    """Set the user's workspace mode after successful login.

    Vendors enter vendor mode automatically.
    Buyers enter buyer mode.
    """

    def get_success_url(self):
        """Determine the destination after a successful login.

        Checks whether the authenticated user belongs to the Vendors group
        and sets their workspace mode accordingly.

        Returns:
            str: The URL for the ShopIT home page.
        """

        # Check whether the authenticated user belongs to Vendors.
        is_vendor = self.request.user.groups.filter(
            name="Vendors"
        ).exists()

        if is_vendor:

            # Automatically open the vendor workspace.
            self.request.session["workspace_mode"] = "vendor"

            return reverse("home")

        # Buyers start in buyer mode.
        self.request.session["workspace_mode"] = "buyer"

        return reverse("home")


def register(request):
    """Register a new user account as either a buyer or a vendor.

    Validates the submitted registration form, saves the new user and,
    when the vendor role is selected, adds the user to the Vendors group.
    Displays the registration form again if validation fails.

    Args:
        request (HttpRequest): The HTTP request containing the submitted
            registration details, if the request method is POST.

    Returns:
        HttpResponse: Redirects the user to the login page after successful
            registration, or renders the registration page with the form.
    """

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():

            # Create the user object without saving it immediately.
            user = form.save(commit=False)

            # Save the user's account details to the database.
            user.save()

            # Check the role selected during registration.
            if form.cleaned_data["role"] == "vendor":

                # Get the Vendors group, or create it if it does not exist.
                vendor_group, created = Group.objects.get_or_create(
                    name="Vendors"
                )

                # Give the new user vendor permissions.
                user.groups.add(vendor_group)

            return redirect("login")

    else:
        form = RegistrationForm()

    # If validation fails, display the form again with its errors.
    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )


@login_required
@require_POST
def become_vendor(request):
    """Upgrade an authenticated buyer account to vendor status.

    Retrieves the Vendors group, creates it if necessary and adds the
    authenticated user to that group.

    Args:
        request (HttpRequest): The HTTP POST request from the authenticated
            user requesting vendor access.

    Returns:
        HttpResponse: Redirects the user to the vendor dashboard.
    """

    vendor_group, created = Group.objects.get_or_create(
        name="Vendors"
    )

    request.user.groups.add(vendor_group)

    return redirect("vendor_dashboard")
