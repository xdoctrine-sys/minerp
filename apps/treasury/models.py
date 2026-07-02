from decimal import Decimal

from django.conf import settings
from django.db import models


class TreasuryTransaction(models.Model):
    TYPE_DEPOSIT = "deposit"
    TYPE_WITHDRAWAL = "withdrawal"
    TYPE_ORDER_PAYMENT = "order_payment"
    TYPE_EXPENSE = "expense"
    TYPE_ADJUSTMENT = "adjustment"

    DIRECTION_IN = "in"
    DIRECTION_OUT = "out"

    TYPE_CHOICES = [
        (TYPE_DEPOSIT, "Deposit"),
        (TYPE_WITHDRAWAL, "Withdrawal"),
        (TYPE_ORDER_PAYMENT, "Order Payment"),
        (TYPE_EXPENSE, "Expense"),
        (TYPE_ADJUSTMENT, "Adjustment"),
    ]

    DIRECTION_CHOICES = [
        (DIRECTION_IN, "In"),
        (DIRECTION_OUT, "Out"),
    ]

    company = models.ForeignKey("companies.Company", on_delete=models.CASCADE, related_name="treasury_transactions")
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_DEPOSIT)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    direction = models.CharField(max_length=10, choices=DIRECTION_CHOICES, default=DIRECTION_IN)
    date = models.DateTimeField()
    description = models.TextField(blank=True)
    related_order = models.ForeignKey("orders.Order", on_delete=models.SET_NULL, null=True, blank=True, related_name="treasury_transactions")
    related_expense = models.ForeignKey("expenses.Expense", on_delete=models.SET_NULL, null=True, blank=True, related_name="treasury_transactions")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="treasury_transactions_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        indexes = [
            models.Index(fields=["company", "date"]),
            models.Index(fields=["company", "type"]),
            models.Index(fields=["company", "direction"]),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.type} - {self.amount}"

    @property
    def signed_amount(self):
        return self.amount if self.direction == self.DIRECTION_IN else -self.amount

    @property
    def arabic_type_label(self):
        labels = {
            self.TYPE_DEPOSIT: "إيداع",
            self.TYPE_WITHDRAWAL: "سحب",
            self.TYPE_ORDER_PAYMENT: "دفعة طلب",
            self.TYPE_EXPENSE: "مصروف",
            self.TYPE_ADJUSTMENT: "تسوية",
        }
        return labels.get(self.type, self.get_type_display())

    @property
    def arabic_direction_label(self):
        labels = {
            self.DIRECTION_IN: "داخل",
            self.DIRECTION_OUT: "خارج",
        }
        return labels.get(self.direction, self.get_direction_display())
