from django.shortcuts import render, redirect
from .forms import RegistrationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.views.decorators.http import require_POST


def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("login")

    else:
        form = RegistrationForm()

    # if validation fails, display the form again with the
    # validation errors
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
