from django.shortcuts import render
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

from accounts_app.forms import InviteUserForm
from accounts_app.models import UserInvitation


class InviteUserView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        # This would be the view where the invited user can join.
        # Here we have to check if the provided token points to an invitation which is valid and not expired.
        ...

    def post(self, request, *args, **kwargs):
        form = InviteUserForm(request.POST)
        
        if form.is_valid():
            # We could further improve this here to first check if an invitation for this email already exists and is not expired
            UserInvitation.objects.filter(email=form.cleaned_data["email"]).delete()

            invitation = UserInvitation(email=form.cleaned_data["email"], invited_by=request.user)
            invitation.save()

            invitation.send_invitation_email()

            # Return partial template for HTMX with success message and close modal trigger
            response = render(request, "accounts_app/invite_modal_content.html", {
                "invite_user_form": InviteUserForm(), 
                "invited": True
            })
            # Add HTMX trigger to close modal after swap
            response["HX-Trigger"] = "closeModal"
            # Add toast notification header
            response["HX-Toast-Message"] = f"Invitation sent successfully to {form.cleaned_data['email']}"
            response["HX-Toast-Type"] = "success"
            return response
        else:
            # Return partial template with form errors
            response = render(request, "accounts_app/invite_modal_content.html", {
                "invite_user_form": form,
                "invited": False
            })
            # Add error toast notification
            if form.errors:
                error_msg = "Please correct the errors in the form"
                if form.errors.get('email'):
                    error_msg = f"Email error: {', '.join(form.errors['email'])}"
                response["HX-Toast-Message"] = error_msg
                response["HX-Toast-Type"] = "error"
            return response