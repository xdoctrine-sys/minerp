from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.companies.decorators import require_active_company, require_company_permission
from apps.companies.models import CompanyMembership


@login_required
@require_active_company
@require_company_permission(CompanyMembership.ROLE_VIEWER)
def index(request):
    stats = [
        {"label": "الرصيد النقدي الحالي", "value": "24,500", "suffix": "QAR", "accent": "emerald"},
        {"label": "الطلبات اليوم", "value": "12", "suffix": "طلب", "accent": "blue"},
        {"label": "قيد الانتظار", "value": "4", "suffix": "طلب", "accent": "amber"},
        {"label": "مصروفات اليوم", "value": "1,250", "suffix": "QAR", "accent": "rose"},
        {"label": "مصروفات الأسبوع", "value": "4,890", "suffix": "QAR", "accent": "violet"},
        {"label": "مصروفات الشهر", "value": "18,240", "suffix": "QAR", "accent": "slate"},
    ]
    latest_orders = [
        {
            "client_name": "شركة البركة",
            "order_number": "ORD-1007",
            "datetime": "اليوم 10:35 ص",
            "source": "واتساب",
            "status": "قيد الانتظار",
            "status_color": "amber",
            "amount": "850 QAR",
        },
        {
            "client_name": "مؤسسة الخليج",
            "order_number": "ORD-1006",
            "datetime": "اليوم 09:10 ص",
            "source": "يدوي",
            "status": "مؤكد",
            "status_color": "blue",
            "amount": "1,240 QAR",
        },
        {
            "client_name": "عميل تجزئة",
            "order_number": "ORD-1005",
            "datetime": "أمس 06:20 م",
            "source": "الموقع",
            "status": "تم التسليم",
            "status_color": "emerald",
            "amount": "420 QAR",
        },
    ]
    return render(request, "dashboard/index.html", {"stats": stats, "latest_orders": latest_orders})
