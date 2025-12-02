from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.utils.translation import gettext as _

from accounts_app.forms import SignUpForm
from accounts_app.models import User


def sign_up(request: HttpRequest) -> HttpResponse:
    if request.method == "GET":
        if request.user.is_authenticated:
            return redirect("home")

        form = SignUpForm()
        return render(request, "accounts_app/sign_up.html", {"form": form})

    elif request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            # Create new user
            user = User.objects.create_user(
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
                first_name=form.cleaned_data["first_name"],
                last_name=form.cleaned_data["last_name"],
                occupation=form.cleaned_data["occupation"],
            )

            # Automatically log in the user
            login(request, user)

            # Return response with success message
            response = render(request, "accounts_app/sign_up.html", {"form": SignUpForm()})
            response["HX-Toast-Message"] = _("Account created successfully! Welcome!")
            response["HX-Toast-Type"] = "success"
            response["HX-Redirect"] = "/"
            return response

        # Return form with errors
        response = render(request, "accounts_app/sign_up.html", {"form": form})
        if form.errors:
            error_msg = "Please correct the errors in the form"
            if form.non_field_errors():
                error_msg = form.non_field_errors()[0]
            elif form.errors.get('email'):
                error_msg = f"Email: {', '.join(form.errors['email'])}"
            elif form.errors.get('password_confirm'):
                error_msg = f"Password: {', '.join(form.errors['password_confirm'])}"
            response["HX-Toast-Message"] = error_msg
            response["HX-Toast-Type"] = "error"
        return response

