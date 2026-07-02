from decimal import Decimal

from django.conf import settings
from django.db import models


class Order(models.Model):
    SOURCE_WEBSITE = "website"
    SOURCE_WHATSAPP = "whatsapp"
    SOURCE_INSTAGRAM = "instagram"
    SOURCE_MANUAL = "manual"
    SOURCE_OTHER = "other"

    STATUS_PENDING = "pending"
    STATUS_CONFIRMED = "confirmed"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"

    PAYMENT_METHOD_CASH = "cash"
    PAYMENT_METHOD_CARD = "card"
    PAYMENT_METHOD_BANK_TRANSFER = "bank_transfer"
    PAYMENT_METHOD_ONLINE = "online"
    PAYMENT_METHOD_OTHER = "other"

    PAYMENT_STATUS_UNPAID = "unpaid"
    PAYMENT_STATUS_PARTIAL = "partial"
    PAYMENT_STATUS_PAID = "paid"
    PAYMENT_STATUS_REFUNDED = "refunded"

    SOURCE_CHOICES = [
        (SOURCE_WEBSITE, "Website"),
        (SOURCE_WHATSAPP, "WhatsApp"),
        (SOURCE_INSTAGRAM, "Instagram"),
        (SOURCE_MANUAL, "Manual"),
        (SOURCE_OTHER, "Other"),
    ]

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_DELIVERED, "Delivered"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    PAYMENT_METHOD_CHOICES = [
        (PAYMENT_METHOD_CASH, "Cash"),
        (PAYMENT_METHOD_CARD, "Card"),
        (PAYMENT_METHOD_BANK_TRANSFER, "Bank Transfer"),
        (PAYMENT_METHOD_ONLINE, "Online"),
        (PAYMENT_METHOD_OTHER, "Other"),
    ]

    PAYMENT_STATUS_CHOICES = [
        (PAYMENT_STATUS_UNPAID, "Unpaid"),
        (PAYMENT_STATUS_PARTIAL, "Partial"),
        (PAYMENT_STATUS_PAID, "Paid"),
        (PAYMENT_STATUS_REFUNDED, "Refunded"),
    ]

    company = models.ForeignKey("companies.Company", on_delete=models.CASCADE, related_name="orders")
    order_number = models.CharField(max_length=30, unique=True, blank=True)
    client_name = models.CharField(max_length=150)
    client_phone = models.CharField(max_length=30, blank=True)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default=SOURCE_MANUAL)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default=PAYMENT_METHOD_CASH)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default=PAYMENT_STATUS_UNPAID)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    delivery_fee = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    remaining_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_orders")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["company", "created_at"]),
            models.Index(fields=["company", "status"]),
            models.Index(fields=["company", "payment_status"]),
        ]

    def __str__(self):
        return self.order_number or f"Order #{self.pk}"

    def _generate_order_number(self):
        if self.order_number:
            return self.order_number
        last_order = Order.objects.order_by("-id").only("id").first()
        next_number = (last_order.id if last_order else 0) + 1
        return f"ORD-{next_number:06d}"

    def sync_payment_status(self):
        total = self.total_amount or Decimal("0.00")
        paid = self.paid_amount or Decimal("0.00")

        if paid <= Decimal("0.00"):
            self.payment_status = self.PAYMENT_STATUS_UNPAID
        elif total > Decimal("0.00") and paid < total:
            self.payment_status = self.PAYMENT_STATUS_PARTIAL
        elif total > Decimal("0.00") and paid >= total:
            self.payment_status = self.PAYMENT_STATUS_PAID
        else:
            self.payment_status = self.PAYMENT_STATUS_UNPAID

        self.remaining_amount = max(total - paid, Decimal("0.00"))

    def refresh_paid_amount_from_payments(self, commit=True):
        total_paid = self.payments.aggregate(total=models.Sum("amount")).get("total") or Decimal("0.00")
        self.paid_amount = total_paid
        self.sync_payment_status()
        if commit:
            self.save(update_fields=["paid_amount", "payment_status", "remaining_amount", "updated_at"])

    def save(self, *args, **kwargs):
        self.order_number = self._generate_order_number()

        if self.total_amount <= Decimal("0.00"):
            self.total_amount = max((self.subtotal - self.discount) + self.delivery_fee, Decimal("0.00"))

        self.sync_payment_status()
        super().save(*args, **kwargs)


class OrderPayment(models.Model):
    company = models.ForeignKey("companies.Company", on_delete=models.CASCADE, related_name="order_payments")
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=Order.PAYMENT_METHOD_CHOICES, default=Order.PAYMENT_METHOD_CASH)
    payment_date = models.DateTimeField()
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="order_payments_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-payment_date", "-created_at"]
        indexes = [
            models.Index(fields=["company", "payment_date"]),
        ]

    def __str__(self):
        return f"{self.order.order_number} - {self.amount}"

    def save(self, *args, **kwargs):
        if not self.company_id and self.order_id:
            self.company = self.order.company
        super().save(*args, **kwargs)
        self.order.refresh_paid_amount_from_payments(commit=True)

    def delete(self, *args, **kwargs):
        order = self.order
        result = super().delete(*args, **kwargs)
        order.refresh_paid_amount_from_payments(commit=True)
        return result
