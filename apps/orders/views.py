from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.companies.decorators import require_active_company, require_company_permission
from apps.companies.models import CompanyMembership


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_STAFF)
def index(request):
    return render(
        request,
        "shared/module_placeholder.html",
        {
            "page_title": "الطلبات",
            "page_description": "واجهة الطلبات الأساسية سيتم استكمالها في المرحلة 3.",
            "page_cta": "إنشاء الطلبات والدفع قريباً",
        },
    )
