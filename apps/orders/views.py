from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.companies.decorators import require_active_company, require_company_permission
from apps.companies.models import CompanyMembership
from apps.companies.services import get_active_company
from apps.treasury.models import TreasuryTransaction

from .forms import OrderFilterForm, OrderForm, OrderPaymentForm
from .models import Order


def _get_company_orders(request):
    active_company = get_active_company(request)
    return (
        Order.objects.filter(company=active_company)
        .select_related("company", "created_by")
        .prefetch_related("payments")
    )


def _create_cash_treasury_transaction(payment):
    if payment.payment_method != Order.PAYMENT_METHOD_CASH:
        return

    TreasuryTransaction.objects.create(
        company=payment.company,
        type=TreasuryTransaction.TYPE_ORDER_PAYMENT,
        amount=payment.amount,
        direction=TreasuryTransaction.DIRECTION_IN,
        date=payment.payment_date,
        description=f"دفعة نقدية للطلب {payment.order.order_number}",
        related_order=payment.order,
        created_by=payment.created_by,
    )


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_VIEWER)
def index(request):
    orders = _get_company_orders(request)
    filter_form = OrderFilterForm(request.GET or None)

    if filter_form.is_valid():
        data = filter_form.cleaned_data
        if data.get("date_from"):
            orders = orders.filter(created_at__date__gte=data["date_from"])
        if data.get("date_to"):
            orders = orders.filter(created_at__date__lte=data["date_to"])
        if data.get("status"):
            orders = orders.filter(status=data["status"])
        if data.get("payment_method"):
            orders = orders.filter(payment_method=data["payment_method"])
        if data.get("payment_status"):
            orders = orders.filter(payment_status=data["payment_status"])
        if data.get("source"):
            orders = orders.filter(source=data["source"])

    summary = orders.aggregate(
        total_orders=Count("id"),
        total_amount=Coalesce(Sum("total_amount"), Decimal("0.00")),
        paid_amount=Coalesce(Sum("paid_amount"), Decimal("0.00")),
        remaining_amount=Coalesce(Sum("remaining_amount"), Decimal("0.00")),
        pending_orders=Count("id", filter=Q(status=Order.STATUS_PENDING)),
    )

    context = {
        "filter_form": filter_form,
        "summary": summary,
        "orders": orders[:50],
    }
    return render(request, "orders/index.html", context)


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_STAFF)
def create(request):
    active_company = get_active_company(request)
    form = OrderForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        order = form.save(commit=False)
        order.company = active_company
        order.created_by = request.user
        order.save()
        messages.success(request, f"تم إنشاء الطلب {order.order_number} بنجاح.")
        return redirect("orders:detail", pk=order.pk)

    return render(
        request,
        "orders/form.html",
        {
            "form": form,
            "page_title": "إنشاء طلب جديد",
            "page_description": "أدخل البيانات الأساسية للطلب.",
            "submit_label": "حفظ الطلب",
            "order": None,
        },
    )


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_VIEWER)
def detail(request, pk):
    order = get_object_or_404(
        _get_company_orders(request),
        pk=pk,
    )
    return render(request, "orders/detail.html", {"order": order})


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_ACCOUNTANT)
def edit(request, pk):
    order = get_object_or_404(_get_company_orders(request), pk=pk)
    form = OrderForm(request.POST or None, instance=order)

    if request.method == "POST" and form.is_valid():
        order = form.save()
        messages.success(request, f"تم تحديث الطلب {order.order_number}.")
        return redirect("orders:detail", pk=order.pk)

    return render(
        request,
        "orders/form.html",
        {
            "form": form,
            "page_title": f"تعديل الطلب {order.order_number}",
            "page_description": "يمكنك تحديث بيانات الطلب والدفع.",
            "submit_label": "حفظ التعديلات",
            "order": order,
        },
    )


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_ACCOUNTANT)
def payment(request, pk):
    order = get_object_or_404(_get_company_orders(request), pk=pk)
    form = OrderPaymentForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        payment_record = form.save(commit=False)
        payment_record.order = order
        payment_record.company = order.company
        payment_record.created_by = request.user
        payment_record.save()
        _create_cash_treasury_transaction(payment_record)
        messages.success(request, "تم تسجيل الدفعة وتحديث حالة السداد.")
        return redirect("orders:detail", pk=order.pk)

    if request.method != "POST":
        form.fields["payment_date"].initial = timezone.localtime().strftime("%Y-%m-%dT%H:%M")

    return render(
        request,
        "orders/payment_form.html",
        {
            "form": form,
            "order": order,
        },
    )
