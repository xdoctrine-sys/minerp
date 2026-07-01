from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CreateCompanyForm
from .models import CompanyMembership
from .services import get_user_memberships


@login_required
def select_company(request):
    form = CreateCompanyForm()

    if request.method == "POST":
        form = CreateCompanyForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                company = form.save()
                CompanyMembership.objects.create(
                    user=request.user,
                    company=company,
                    role=CompanyMembership.ROLE_OWNER,
                    is_active=True,
                )
            request.session["active_company_id"] = company.id
            messages.success(request, f"تم إنشاء الشركة {company.name} وتفعيلها بنجاح.")
            return redirect("dashboard:index")

        messages.error(request, "تعذر إنشاء الشركة. راجع البيانات ثم حاول مرة أخرى.")

    memberships = list(get_user_memberships(request.user))
    if len(memberships) == 1:
        request.session["active_company_id"] = memberships[0].company_id
        return redirect("dashboard:index")

    return render(
        request,
        "companies/select_company.html",
        {
            "memberships": memberships,
            "company_form": form,
        },
    )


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
