from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "company", "sku", "price", "cost_price", "is_active")
    list_filter = ("company", "is_active")
    search_fields = ("name", "sku")
    readonly_fields = ("created_at", "updated_at")
