from .services import get_active_membership


class ActiveCompanyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        membership = get_active_membership(request)
        request.active_company_membership = membership
        request.active_company = membership.company if membership else None
        return self.get_response(request)
