from django.urls import path

from .views import create, detail, edit, index, payment

app_name = "orders"

urlpatterns = [
    path("", index, name="index"),
    path("create/", create, name="create"),
    path("<int:pk>/", detail, name="detail"),
    path("<int:pk>/edit/", edit, name="edit"),
    path("<int:pk>/payment/", payment, name="payment"),
]
