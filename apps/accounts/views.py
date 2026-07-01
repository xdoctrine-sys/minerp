from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect

from .forms import ERPAuthenticationForm
from apps.companies.services import get_user_memberships


class ERPLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True
    authentication_form = ERPAuthenticationForm


def post_login_redirect(request):
    if not request.user.is_authenticated:
        return redirect("accounts:login")

    memberships = list(get_user_memberships(request.user))
    if len(memberships) == 1:
        request.session["active_company_id"] = memberships[0].company_id
        return redirect("dashboard:index")

    if memberships:
        return redirect("companies:select")

    messages.warning(request, "لا توجد أي شركة مرتبطة بهذا المستخدم حالياً.")
    return redirect("companies:select")
