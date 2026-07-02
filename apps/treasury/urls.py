from django.urls import path

from .views import create, index, reset_balance

app_name = "treasury"

urlpatterns = [
    path("", index, name="index"),
    path("create/", create, name="create"),
    path("reset-balance/", reset_balance, name="reset_balance"),
]
