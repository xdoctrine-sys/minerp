from .services import get_active_membership


def active_company(request):
    membership = get_active_membership(request) if getattr(request, "user", None) else None
    return {
        "active_company": membership.company if membership else None,
        "active_company_membership": membership,
    }
