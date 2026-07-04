from .forms import CreateCompanyForm
from .services import get_active_membership, get_user_memberships


def active_company(request):
    membership = get_active_membership(request) if getattr(request, "user", None) else None
    memberships = get_user_memberships(request.user) if getattr(request, "user", None) else []
    open_company_modal = request.session.pop("open_company_modal", False) if getattr(request, "session", None) else False
    return {
        "active_company": membership.company if membership else None,
        "active_company_membership": membership,
        "company_memberships": memberships,
        "company_create_form": CreateCompanyForm(),
        "open_company_modal": open_company_modal,
    }
