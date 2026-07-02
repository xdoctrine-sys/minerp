from datetime import datetime, time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.companies.models import Company, CompanyMembership
from apps.expenses.models import Expense, ExpenseCategory
from apps.orders.models import Order, OrderPayment
from apps.products.models import Product
from apps.treasury.models import TreasuryTransaction


class Command(BaseCommand):
    help = "Seed a dedicated demo company with realistic ERP sample data."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="demo_owner", help="Demo username")
        parser.add_argument("--email", default="demo@kherp.me", help="Demo email")
        parser.add_argument("--password", default="demo12345", help="Demo password")
        parser.add_argument("--company-name", default="شركة التجربة", help="Demo company name")

    def handle(self, *args, **options):
        username = options["username"].strip()
        email = options["email"].strip()
        password = options["password"]
        company_name = options["company_name"].strip() or "شركة التجربة"
        company_slug = slugify(company_name) or "demo-company"

        with transaction.atomic():
            user = self._upsert_demo_user(username=username, email=email, password=password)
            company = self._upsert_demo_company(name=company_name, slug=company_slug)
            self._upsert_membership(user=user, company=company)
            self._reset_company_business_data(company)

            categories = self._create_categories(company)
            self._create_products(company)
            self._create_manual_treasury(company=company, user=user)
            orders = self._create_orders(company=company, user=user)
            self._create_expenses(company=company, user=user, categories=categories)

        self.stdout.write(self.style.SUCCESS("Demo ERP seed completed successfully."))
        self.stdout.write(f"User: {user.username}")
        self.stdout.write(f"Email: {user.email}")
        self.stdout.write(f"Password: {password}")
        self.stdout.write(f"Company slug: {company.slug}")
        self.stdout.write(f"Orders: {len(orders)}")
        self.stdout.write(f"Products: {company.products.count()}")
        self.stdout.write(f"Expenses: {company.expenses.count()}")
        self.stdout.write(f"Treasury transactions: {company.treasury_transactions.count()}")

    def _upsert_demo_user(self, username, email, password):
        user_model = get_user_model()
        user, created = user_model.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "is_active": True,
            },
        )

        updated_fields = []
        if user.email != email:
            user.email = email
            updated_fields.append("email")
        if not user.is_active:
            user.is_active = True
            updated_fields.append("is_active")

        user.set_password(password)
        updated_fields.append("password")
        user.save(update_fields=updated_fields)

        label = "created" if created else "updated"
        self.stdout.write(self.style.SUCCESS(f"Demo user {label}: {username}"))
        return user

    def _upsert_demo_company(self, name, slug):
        company, created = Company.objects.update_or_create(
            slug=slug,
            defaults={
                "name": name,
                "is_active": True,
            },
        )
        label = "created" if created else "updated"
        self.stdout.write(self.style.SUCCESS(f"Demo company {label}: {company.slug}"))
        return company

    def _upsert_membership(self, user, company):
        membership, created = CompanyMembership.objects.update_or_create(
            user=user,
            company=company,
            defaults={
                "role": CompanyMembership.ROLE_OWNER,
                "is_active": True,
            },
        )
        label = "created" if created else "updated"
        self.stdout.write(self.style.SUCCESS(f"Demo membership {label}: {user.username} -> {company.slug}"))
        return membership

    def _reset_company_business_data(self, company):
        company.treasury_transactions.all().delete()
        company.order_payments.all().delete()
        company.orders.all().delete()
        company.expenses.all().delete()
        company.expense_categories.all().delete()
        company.products.all().delete()
        self.stdout.write(self.style.WARNING(f"Existing demo business data cleared for {company.slug}."))

    def _make_aware(self, date_value, hour, minute=0):
        naive = datetime.combine(date_value, time(hour=hour, minute=minute))
        return timezone.make_aware(naive, timezone.get_current_timezone())

    def _create_categories(self, company):
        category_names = [
            "إيجار",
            "شحن وتوصيل",
            "إعلانات وتسويق",
            "مشتريات تشغيلية",
        ]
        categories = {}
        for name in category_names:
            category = ExpenseCategory.objects.create(company=company, name=name, is_active=True)
            categories[name] = category
        return categories

    def _create_products(self, company):
        products = [
            {
                "name": "طاولة مكتب تنفيذية",
                "sku": "DEMO-DESK-01",
                "price": Decimal("950.00"),
                "cost_price": Decimal("650.00"),
            },
            {
                "name": "كرسي مريح",
                "sku": "DEMO-CHAIR-01",
                "price": Decimal("420.00"),
                "cost_price": Decimal("260.00"),
            },
            {
                "name": "خزانة ملفات",
                "sku": "DEMO-CAB-01",
                "price": Decimal("680.00"),
                "cost_price": Decimal("430.00"),
            },
            {
                "name": "ستاند شاشة",
                "sku": "DEMO-STD-01",
                "price": Decimal("180.00"),
                "cost_price": Decimal("95.00"),
            },
        ]
        for payload in products:
            Product.objects.create(company=company, **payload)

    def _create_orders(self, company, user):
        today = timezone.localdate()
        order_specs = [
            {
                "order_number": "DEMO-ORD-001",
                "client_name": "مؤسسة النور",
                "client_phone": "55510001",
                "source": Order.SOURCE_WHATSAPP,
                "status": Order.STATUS_DELIVERED,
                "payment_method": Order.PAYMENT_METHOD_CASH,
                "subtotal": Decimal("850.00"),
                "discount": Decimal("50.00"),
                "delivery_fee": Decimal("30.00"),
                "notes": "تم التسليم بالكامل للعميل.",
                "created_at": self._make_aware(today - timedelta(days=4), 10, 15),
                "payments": [
                    {
                        "amount": Decimal("830.00"),
                        "payment_method": Order.PAYMENT_METHOD_CASH,
                        "payment_date": self._make_aware(today - timedelta(days=4), 11, 0),
                        "note": "دفعة نقدية كاملة",
                    }
                ],
            },
            {
                "order_number": "DEMO-ORD-002",
                "client_name": "شركة البيان",
                "client_phone": "55510002",
                "source": Order.SOURCE_INSTAGRAM,
                "status": Order.STATUS_CONFIRMED,
                "payment_method": Order.PAYMENT_METHOD_CARD,
                "subtotal": Decimal("420.00"),
                "discount": Decimal("0.00"),
                "delivery_fee": Decimal("25.00"),
                "notes": "طلب مؤكد ببطاقة دفع.",
                "created_at": self._make_aware(today - timedelta(days=2), 13, 20),
                "payments": [
                    {
                        "amount": Decimal("445.00"),
                        "payment_method": Order.PAYMENT_METHOD_CARD,
                        "payment_date": self._make_aware(today - timedelta(days=2), 14, 10),
                        "note": "دفع عبر البطاقة",
                    }
                ],
            },
            {
                "order_number": "DEMO-ORD-003",
                "client_name": "مكتب الريادة",
                "client_phone": "55510003",
                "source": Order.SOURCE_MANUAL,
                "status": Order.STATUS_PENDING,
                "payment_method": Order.PAYMENT_METHOD_CASH,
                "subtotal": Decimal("300.00"),
                "discount": Decimal("0.00"),
                "delivery_fee": Decimal("20.00"),
                "notes": "تم استلام عربون فقط.",
                "created_at": self._make_aware(today - timedelta(days=1), 16, 45),
                "payments": [
                    {
                        "amount": Decimal("100.00"),
                        "payment_method": Order.PAYMENT_METHOD_CASH,
                        "payment_date": self._make_aware(today - timedelta(days=1), 17, 0),
                        "note": "عربون نقدي",
                    }
                ],
            },
            {
                "order_number": "DEMO-ORD-004",
                "client_name": "عميل صالة العرض",
                "client_phone": "55510004",
                "source": Order.SOURCE_WEBSITE,
                "status": Order.STATUS_CANCELLED,
                "payment_method": Order.PAYMENT_METHOD_OTHER,
                "subtotal": Decimal("150.00"),
                "discount": Decimal("0.00"),
                "delivery_fee": Decimal("0.00"),
                "notes": "تم الإلغاء قبل التأكيد النهائي.",
                "created_at": self._make_aware(today, 9, 30),
                "payments": [],
            },
        ]

        orders = []
        for spec in order_specs:
            created_at = spec.pop("created_at")
            payments = spec.pop("payments")
            order = Order.objects.create(company=company, created_by=user, **spec)
            Order.objects.filter(pk=order.pk).update(created_at=created_at, updated_at=created_at)
            order.refresh_from_db()

            for payment_spec in payments:
                payment = OrderPayment.objects.create(
                    order=order,
                    company=company,
                    created_by=user,
                    **payment_spec,
                )
                if payment.payment_method == Order.PAYMENT_METHOD_CASH:
                    TreasuryTransaction.objects.create(
                        company=company,
                        type=TreasuryTransaction.TYPE_ORDER_PAYMENT,
                        amount=payment.amount,
                        direction=TreasuryTransaction.DIRECTION_IN,
                        date=payment.payment_date,
                        description=f"دفعة نقدية للطلب {order.order_number}",
                        related_order=order,
                        created_by=user,
                    )

            orders.append(order)
        return orders

    def _create_expenses(self, company, user, categories):
        today = timezone.localdate()
        expense_specs = [
            {
                "date": today - timedelta(days=3),
                "amount": Decimal("1200.00"),
                "category": categories["إيجار"],
                "payment_method": Expense.PAYMENT_METHOD_BANK_TRANSFER,
                "description": "دفعة إيجار شهرية للمكتب.",
                "status": Expense.STATUS_APPROVED,
            },
            {
                "date": today - timedelta(days=1),
                "amount": Decimal("180.00"),
                "category": categories["شحن وتوصيل"],
                "payment_method": Expense.PAYMENT_METHOD_CASH,
                "description": "تكلفة شحن طلبات داخل المدينة.",
                "status": Expense.STATUS_APPROVED,
            },
            {
                "date": today,
                "amount": Decimal("250.00"),
                "category": categories["إعلانات وتسويق"],
                "payment_method": Expense.PAYMENT_METHOD_CARD,
                "description": "حملة إعلانية تجريبية.",
                "status": Expense.STATUS_PENDING,
            },
        ]

        for spec in expense_specs:
            expense = Expense.objects.create(company=company, created_by=user, **spec)
            if expense.status == Expense.STATUS_APPROVED and expense.payment_method == Expense.PAYMENT_METHOD_CASH:
                TreasuryTransaction.objects.create(
                    company=company,
                    type=TreasuryTransaction.TYPE_EXPENSE,
                    amount=expense.amount,
                    direction=TreasuryTransaction.DIRECTION_OUT,
                    date=self._make_aware(expense.date, 12, 0),
                    description=expense.description or f"مصروف نقدي - {expense.category.name}",
                    related_expense=expense,
                    created_by=user,
                )

    def _create_manual_treasury(self, company, user):
        today = timezone.localdate()
        TreasuryTransaction.objects.create(
            company=company,
            type=TreasuryTransaction.TYPE_DEPOSIT,
            amount=Decimal("3000.00"),
            direction=TreasuryTransaction.DIRECTION_IN,
            date=self._make_aware(today - timedelta(days=6), 9, 0),
            description="رصيد افتتاحي للخزينة",
            created_by=user,
        )
        TreasuryTransaction.objects.create(
            company=company,
            type=TreasuryTransaction.TYPE_WITHDRAWAL,
            amount=Decimal("200.00"),
            direction=TreasuryTransaction.DIRECTION_OUT,
            date=self._make_aware(today - timedelta(days=2), 18, 30),
            description="سحب تشغيلي بسيط",
            created_by=user,
        )
