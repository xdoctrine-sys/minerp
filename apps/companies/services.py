from apps.companies.models import CompanyMembership

ROLE_ORDER = {
    CompanyMembership.ROLE_VIEWER: 10,
    CompanyMembership.ROLE_STAFF: 20,
    CompanyMembership.ROLE_ACCOUNTANT: 30,
    CompanyMembership.ROLE_ADMIN: 40,
    CompanyMembership.ROLE_OWNER: 50,
}


def get_user_memberships(user):
    if not getattr(user, "is_authenticated", False):
        return CompanyMembership.objects.none()
    return (
        CompanyMembership.objects.select_related("company")
        .filter(user=user, is_active=True, company__is_active=True)
        .order_by("company__name")
    )


def get_active_membership(request):
    memberships = get_user_memberships(request.user)
    active_company_id = request.session.get("active_company_id")

    if active_company_id:
        membership = memberships.filter(company_id=active_company_id).first()
        if membership:
            return membership

    available_memberships = list(memberships[:2])
    if len(available_memberships) == 1:
        membership = available_memberships[0]
        request.session["active_company_id"] = membership.company_id
        return membership

    return None


def get_active_company(request):
    membership = get_active_membership(request)
    return membership.company if membership else None


def role_meets_minimum(role, minimum_role):
    return ROLE_ORDER.get(role, 0) >= ROLE_ORDER.get(minimum_role, 0)
