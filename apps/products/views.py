from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.companies.decorators import require_active_company, require_company_permission
from apps.companies.models import CompanyMembership


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_VIEWER)
def index(request):
    return render(
        request,
        "shared/module_placeholder.html",
        {
            "page_title": "المنتجات",
            "page_description": "المنتجات البسيطة ستظهر في المرحلة 2 مع النماذج الأساسية.",
            "page_cta": "إدارة المنتجات قريباً",
        },
    )
