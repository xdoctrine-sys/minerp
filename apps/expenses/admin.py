from django.contrib import admin

from .models import Expense, ExpenseCategory


@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "company", "is_active")
    list_filter = ("company", "is_active")
    search_fields = ("name",)


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("category", "company", "date", "amount", "payment_method", "status", "created_by")
    list_filter = ("company", "status", "payment_method", "date")
    search_fields = ("category__name", "description")
    readonly_fields = ("created_at", "updated_at")
