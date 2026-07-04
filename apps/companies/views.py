from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import CreateCompanyForm
from .models import CompanyMembership
from .services import get_user_memberships


def _safe_redirect_target(request, value, default_name="dashboard:index"):
    if value and url_has_allowed_host_and_scheme(value, allowed_hosts={request.get_host()}):
        return value
    return default_name


def _create_company_membership(request, form):
    with transaction.atomic():
        company = form.save()
        CompanyMembership.objects.create(
            user=request.user,
            company=company,
            role=CompanyMembership.ROLE_OWNER,
            is_active=True,
        )
    request.session["active_company_id"] = company.id
    return company


@login_required
def select_company(request):
    form = CreateCompanyForm()

    if request.method == "POST":
        form = CreateCompanyForm(request.POST)
        if form.is_valid():
            company = _create_company_membership(request, form)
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
def create_company(request):
    if request.method != "POST":
        return redirect("companies:select")

    form = CreateCompanyForm(request.POST)
    next_url = request.POST.get("next", "").strip()

    if form.is_valid():
        company = _create_company_membership(request, form)
        messages.success(request, f"تم إنشاء الشركة {company.name} وتفعيلها بنجاح.")
        return redirect(_safe_redirect_target(request, next_url))

    request.session["open_company_modal"] = True
    messages.error(request, "تعذر إنشاء الشركة. راجع الاسم ثم حاول مرة أخرى.")
    return redirect(_safe_redirect_target(request, next_url, default_name="companies:select"))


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
