from django.contrib import admin

from .models import TreasuryTransaction


@admin.register(TreasuryTransaction)
class TreasuryTransactionAdmin(admin.ModelAdmin):
    list_display = ("company", "type", "direction", "amount", "date", "created_by")
    list_filter = ("company", "type", "direction", "date")
    search_fields = ("description", "related_order__order_number")
    readonly_fields = ("created_at",)
