from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from .models import CompanyMembership
from .services import get_active_membership, role_meets_minimum


def require_active_company(view_func):
    @wraps(view_func)
    @login_required
    def wrapped(request, *args, **kwargs):
        membership = get_active_membership(request)
        if membership is None:
            messages.info(request, "اختر الشركة النشطة أولاً.")
            return redirect("companies:select")
        return view_func(request, *args, **kwargs)

    return wrapped


def require_company_permission(minimum_role=CompanyMembership.ROLE_VIEWER):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped(request, *args, **kwargs):
            membership = get_active_membership(request)
            if membership is None:
                messages.info(request, "اختر الشركة النشطة أولاً.")
                return redirect("companies:select")
            if not role_meets_minimum(membership.role, minimum_role):
                messages.error(request, "ليس لديك مستوى الصلاحية الكافي.")
                return redirect("dashboard:index")
            return view_func(request, *args, **kwargs)

        return wrapped

    return decorator
