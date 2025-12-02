from django.shortcuts import render
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

from accounts_app.forms import EditUserForm, InviteUserForm


class ProfileView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        return render(request, "accounts_app/profile.html", {"form": EditUserForm(instance=request.user), "invite_user_form": InviteUserForm() })
    
    def post(self, request, *args, **kwargs):
        form = EditUserForm(request.POST, instance=request.user)
        invite_user_form = InviteUserForm()

        response = render(request, "accounts_app/profile.html", {"form": form, "invite_user_form": invite_user_form})
        
        if form.is_valid():
            form.save()
            # Refresh user from database to get updated data
            request.user.refresh_from_db()
            # Add success toast notification
            response["HX-Toast-Message"] = "Profile updated successfully"
            response["HX-Toast-Type"] = "success"
        else:
            # Add error toast notification
            if form.errors:
                error_msg = "Please correct the errors in the form"
                response["HX-Toast-Message"] = error_msg
                response["HX-Toast-Type"] = "error"
        
        return response