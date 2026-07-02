from django.urls import path

from .views import create, edit, index

app_name = "expenses"

urlpatterns = [
    path("", index, name="index"),
    path("create/", create, name="create"),
    path("<int:pk>/edit/", edit, name="edit"),
]
