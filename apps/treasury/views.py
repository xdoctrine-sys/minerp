from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Case, Count, DecimalField, F, Q, Sum, When
from django.db.models.functions import Coalesce
from django.shortcuts import redirect, render
from django.utils import timezone

from apps.companies.decorators import require_active_company, require_company_permission
from apps.companies.models import CompanyMembership
from apps.companies.services import get_active_company

from .forms import TreasuryFilterForm, TreasuryTransactionForm
from .models import TreasuryTransaction


def _get_company_transactions(request):
    active_company = get_active_company(request)
    return TreasuryTransaction.objects.filter(company=active_company).select_related(
        "created_by", "related_order", "related_expense"
    )


def _signed_sum():
    return Sum(
        Case(
            When(direction=TreasuryTransaction.DIRECTION_IN, then=F("amount")),
            When(direction=TreasuryTransaction.DIRECTION_OUT, then=F("amount") * Decimal("-1.00")),
            default=Decimal("0.00"),
            output_field=DecimalField(max_digits=12, decimal_places=2),
        )
    )


def _aggregate_summary(queryset):
    totals = queryset.aggregate(
        balance=Coalesce(_signed_sum(), Decimal("0.00")),
        total_in=Coalesce(Sum("amount", filter=Q(direction=TreasuryTransaction.DIRECTION_IN)), Decimal("0.00")),
        total_out=Coalesce(Sum("amount", filter=Q(direction=TreasuryTransaction.DIRECTION_OUT)), Decimal("0.00")),
    )
    return totals


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_ACCOUNTANT)
def index(request):
    transactions = _get_company_transactions(request)
    filter_form = TreasuryFilterForm(request.GET or None)

    if filter_form.is_valid():
        data = filter_form.cleaned_data
        if data.get("date_from"):
            transactions = transactions.filter(date__date__gte=data["date_from"])
        if data.get("date_to"):
            transactions = transactions.filter(date__date__lte=data["date_to"])

    current_balance = _aggregate_summary(_get_company_transactions(request))["balance"]
    period_summary = transactions.aggregate(
        total_all=Coalesce(Sum("amount"), Decimal("0.00")),
        total_in=Coalesce(
            Sum("amount", filter=Q(direction=TreasuryTransaction.DIRECTION_IN)),
            Decimal("0.00"),
        ),
        total_out=Coalesce(
            Sum("amount", filter=Q(direction=TreasuryTransaction.DIRECTION_OUT)),
            Decimal("0.00"),
        ),
        total_net=Coalesce(_signed_sum(), Decimal("0.00")),
        total_count=Count("id"),
    )

    return render(
        request,
        "treasury/index.html",
        {
            "filter_form": filter_form,
            "transactions": transactions[:60],
            "current_balance": current_balance,
            "period_summary": period_summary,
        },
    )


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_ACCOUNTANT)
def create(request):
    active_company = get_active_company(request)
    form = TreasuryTransactionForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        transaction_record = form.save(commit=False)
        transaction_record.company = active_company
        transaction_record.created_by = request.user
        if transaction_record.type == TreasuryTransaction.TYPE_DEPOSIT:
            transaction_record.direction = TreasuryTransaction.DIRECTION_IN
        elif transaction_record.type == TreasuryTransaction.TYPE_WITHDRAWAL:
            transaction_record.direction = TreasuryTransaction.DIRECTION_OUT
        elif not transaction_record.direction:
            transaction_record.direction = TreasuryTransaction.DIRECTION_IN
        transaction_record.save()
        messages.success(request, "تم إنشاء معاملة الخزينة بنجاح.")
        return redirect("treasury:index")

    return render(
        request,
        "treasury/form.html",
        {
            "form": form,
            "page_title": "معاملة جديدة",
            "page_description": "أدخل حركة يدوية على الخزينة للشركة النشطة.",
            "submit_label": "حفظ المعاملة",
        },
    )


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_ACCOUNTANT)
def reset_balance(request):
    if request.method != "POST":
        return redirect("treasury:index")

    active_company = get_active_company(request)
    balance = _aggregate_summary(_get_company_transactions(request))["balance"]
    if balance == Decimal("0.00"):
        messages.info(request, "الرصيد الحالي يساوي صفر بالفعل.")
        return redirect("treasury:index")

    direction = TreasuryTransaction.DIRECTION_OUT if balance > 0 else TreasuryTransaction.DIRECTION_IN
    amount = abs(balance)

    with transaction.atomic():
        TreasuryTransaction.objects.create(
            company=active_company,
            type=TreasuryTransaction.TYPE_ADJUSTMENT,
            amount=amount,
            direction=direction,
            date=timezone.now(),
            description="تصفير الرصيد للوصول إلى صفر",
            created_by=request.user,
        )

    messages.success(request, "تم إنشاء حركة تسوية وتصفير الرصيد بنجاح.")
    return redirect("treasury:index")
