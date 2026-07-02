from django.contrib import admin

from .models import Order, OrderPayment


class OrderPaymentInline(admin.TabularInline):
    model = OrderPayment
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "company",
        "client_name",
        "status",
        "payment_status",
        "total_amount",
        "paid_amount",
        "remaining_amount",
        "created_at",
    )
    list_filter = ("company", "status", "payment_method", "payment_status", "source")
    search_fields = ("order_number", "client_name", "client_phone")
    readonly_fields = ("order_number", "remaining_amount", "created_at", "updated_at")
    inlines = [OrderPaymentInline]


@admin.register(OrderPayment)
class OrderPaymentAdmin(admin.ModelAdmin):
    list_display = ("order", "company", "amount", "payment_method", "payment_date", "created_by")
    list_filter = ("company", "payment_method", "payment_date")
    search_fields = ("order__order_number", "note")
