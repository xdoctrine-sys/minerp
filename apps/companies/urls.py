from django.urls import path

from .views import create_company, select_company, switch_company

app_name = "companies"

urlpatterns = [
    path("select/", select_company, name="select"),
    path("create/", create_company, name="create"),
    path("switch/<int:company_id>/", switch_company, name="switch"),
]
