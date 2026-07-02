from decimal import Decimal
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Case, Count, DecimalField, F, Sum, When
from django.db.models.functions import Coalesce
from django.shortcuts import render
from django.utils import timezone

from apps.companies.decorators import require_active_company, require_company_permission
from apps.companies.models import CompanyMembership
from apps.companies.services import get_active_company
from apps.expenses.models import Expense
from apps.orders.models import Order
from apps.treasury.models import TreasuryTransaction


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_VIEWER)
def index(request):
    active_company = get_active_company(request)
    today = timezone.localdate()
    week_start = today - timedelta(days=6)
    month_start = today.replace(day=1)

    orders = Order.objects.filter(company=active_company)
    expenses = Expense.objects.filter(company=active_company, status=Expense.STATUS_APPROVED)
    treasury = TreasuryTransaction.objects.filter(company=active_company)

    treasury_totals = treasury.aggregate(
        balance=Coalesce(
            Sum(
                Case(
                    When(direction=TreasuryTransaction.DIRECTION_IN, then=F("amount")),
                    When(direction=TreasuryTransaction.DIRECTION_OUT, then=F("amount") * Decimal("-1.00")),
                    default=Decimal("0.00"),
                    output_field=DecimalField(max_digits=12, decimal_places=2),
                )
            ),
            Decimal("0.00"),
        )
    )

    stats = [
        {
            "label": "الرصيد النقدي الحالي",
            "value": treasury_totals["balance"],
            "suffix": "QAR",
            "accent": "emerald",
        },
        {
            "label": "الطلبات اليوم",
            "value": orders.filter(created_at__date=today).count(),
            "suffix": "طلب",
            "accent": "blue",
        },
        {
            "label": "قيد الانتظار",
            "value": orders.filter(status=Order.STATUS_PENDING).count(),
            "suffix": "طلب",
            "accent": "amber",
        },
        {
            "label": "مصروفات اليوم",
            "value": expenses.filter(date=today).aggregate(total=Coalesce(Sum("amount"), Decimal("0.00")))["total"],
            "suffix": "QAR",
            "accent": "rose",
        },
        {
            "label": "مصروفات الأسبوع",
            "value": expenses.filter(date__gte=week_start, date__lte=today).aggregate(total=Coalesce(Sum("amount"), Decimal("0.00")))["total"],
            "suffix": "QAR",
            "accent": "violet",
        },
        {
            "label": "مصروفات الشهر",
            "value": expenses.filter(date__gte=month_start, date__lte=today).aggregate(total=Coalesce(Sum("amount"), Decimal("0.00")))["total"],
            "suffix": "QAR",
            "accent": "slate",
        },
    ]

    latest_orders = orders.order_by("-created_at")[:5]
    order_summary = orders.aggregate(
        total_orders=Count("id"),
        total_amount=Coalesce(Sum("total_amount"), Decimal("0.00")),
        paid_amount=Coalesce(Sum("paid_amount"), Decimal("0.00")),
    )
    order_summary["remaining_amount"] = order_summary["total_amount"] - order_summary["paid_amount"]

    return render(
        request,
        "dashboard/index.html",
        {
            "stats": stats,
            "latest_orders": latest_orders,
            "order_summary": order_summary,
        },
    )
