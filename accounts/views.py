from django.shortcuts import render, redirect
from .forms import RegistrationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.views.decorators.http import require_POST
from django.contrib.auth.views import LoginView
from django.urls import reverse


class CustomLoginView(LoginView):
    """
    Set the user's workspace mode after successful login.

    Vendors enter vendor mode automatically.
    Buyers enter buyer mode.
    """

    def get_success_url(self):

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
    vendor_group, created = Group.objects.get_or_create(
        name="Vendors"
    )

    request.user.groups.add(vendor_group)

    return redirect("vendor_dashboard")
