from datetime import datetime, time
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.companies.decorators import require_active_company, require_company_permission
from apps.companies.models import CompanyMembership
from apps.companies.services import get_active_company
from apps.treasury.models import TreasuryTransaction

from .forms import ExpenseFilterForm, ExpenseForm
from .models import Expense


def _get_company_expenses(request):
    active_company = get_active_company(request)
    return (
        Expense.objects.filter(company=active_company)
        .select_related("category", "created_by")
        .prefetch_related("treasury_transactions")
    )


def _expense_transaction_datetime(expense):
    naive = datetime.combine(expense.date, time(hour=12))
    return timezone.make_aware(naive, timezone.get_current_timezone())


def _sync_expense_treasury(expense):
    qs = TreasuryTransaction.objects.filter(
        company=expense.company,
        type=TreasuryTransaction.TYPE_EXPENSE,
        related_expense=expense,
    )
    if expense.status == Expense.STATUS_APPROVED and expense.payment_method == Expense.PAYMENT_METHOD_CASH:
        TreasuryTransaction.objects.update_or_create(
            company=expense.company,
            type=TreasuryTransaction.TYPE_EXPENSE,
            related_expense=expense,
            defaults={
                "amount": expense.amount,
                "direction": TreasuryTransaction.DIRECTION_OUT,
                "date": _expense_transaction_datetime(expense),
                "description": expense.description or f"مصروف نقدي - {expense.category.name}",
                "created_by": expense.created_by,
            },
        )
    else:
        qs.delete()


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_VIEWER)
def index(request):
    active_company = get_active_company(request)
    expenses = _get_company_expenses(request)
    filter_form = ExpenseFilterForm(request.GET or None, company=active_company)

    if filter_form.is_valid():
        data = filter_form.cleaned_data
        if data.get("category"):
            expenses = expenses.filter(category=data["category"])
        if data.get("date_from"):
            expenses = expenses.filter(date__gte=data["date_from"])
        if data.get("date_to"):
            expenses = expenses.filter(date__lte=data["date_to"])

    summary = expenses.aggregate(
        total_amount=Coalesce(Sum("amount"), Decimal("0.00")),
        total_count=Count("id"),
        approved_count=Count("id", filter=Q(status=Expense.STATUS_APPROVED)),
    )

    return render(
        request,
        "expenses/index.html",
        {
            "filter_form": filter_form,
            "summary": summary,
            "expenses": expenses[:50],
        },
    )


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_ACCOUNTANT)
def create(request):
    active_company = get_active_company(request)
    form = ExpenseForm(request.POST or None, request.FILES or None, company=active_company)

    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            expense = form.save(commit=False)
            expense.company = active_company
            expense.created_by = request.user
            expense.save()
            _sync_expense_treasury(expense)
        messages.success(request, "تم تسجيل المصروف بنجاح.")
        return redirect("expenses:index")

    return render(
        request,
        "expenses/form.html",
        {
            "form": form,
            "page_title": "تسجيل مصروف",
            "page_description": "أدخل بيانات المصروف للشركة النشطة.",
            "submit_label": "حفظ المصروف",
            "expense": None,
        },
    )


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_ACCOUNTANT)
def edit(request, pk):
    active_company = get_active_company(request)
    expense = get_object_or_404(_get_company_expenses(request), pk=pk)
    form = ExpenseForm(request.POST or None, request.FILES or None, instance=expense, company=active_company)

    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            expense = form.save()
            _sync_expense_treasury(expense)
        messages.success(request, "تم تحديث المصروف بنجاح.")
        return redirect("expenses:index")

    return render(
        request,
        "expenses/form.html",
        {
            "form": form,
            "page_title": "تعديل المصروف",
            "page_description": "يمكنك تعديل التصنيف والمبلغ والحالة.",
            "submit_label": "حفظ التعديلات",
            "expense": expense,
        },
    )
