from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.companies.decorators import require_active_company, require_company_permission
from apps.companies.models import CompanyMembership


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_ACCOUNTANT)
def index(request):
    return render(
        request,
        "shared/module_placeholder.html",
        {
            "page_title": "إدارة الخزينة",
            "page_description": "سجل الخزينة والتصفير سيتم تنفيذهما في المرحلة 5.",
            "page_cta": "إضافة معاملة جديدة قريباً",
        },
    )
