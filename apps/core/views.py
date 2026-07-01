from django.shortcuts import redirect


def home(request):
    if request.user.is_authenticated:
        return redirect("accounts:post_login_redirect")
    return redirect("accounts:login")
