from django.contrib.auth.views import LogoutView
from django.urls import path

from .views import ERPLoginView, post_login_redirect

app_name = "accounts"

urlpatterns = [
    path("login/", ERPLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("redirect/", post_login_redirect, name="post_login_redirect"),
]
