from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import CompanyMembership
from .services import get_user_memberships


@login_required
def select_company(request):
    memberships = list(get_user_memberships(request.user))
    if len(memberships) == 1:
        request.session["active_company_id"] = memberships[0].company_id
        return redirect("dashboard:index")

    return render(request, "companies/select_company.html", {"memberships": memberships})


@login_required
def switch_company(request, company_id):
    membership = get_object_or_404(
        CompanyMembership.objects.select_related("company"),
        user=request.user,
        company_id=company_id,
        is_active=True,
        company__is_active=True,
    )
    request.session["active_company_id"] = membership.company_id
    messages.success(request, f"تم تفعيل الشركة: {membership.company.name}.")
    return redirect("dashboard:index")
