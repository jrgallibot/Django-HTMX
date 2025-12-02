from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.contrib.auth import logout
from django.contrib import messages
from django.utils.translation import gettext as _


def sign_out(request: HttpRequest) -> HttpResponse:
    logout(request)
    messages.success(request, _("You have been logged out successfully."))
    return redirect("sign_in")
