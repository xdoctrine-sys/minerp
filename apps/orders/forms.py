from django import forms
from django.utils import timezone

from .models import Order, OrderPayment


INPUT_CLASS = (
    "block w-full rounded-2xl border-slate-200 px-4 py-3 text-sm "
    "focus:border-emerald-500 focus:ring-emerald-500"
)

TEXTAREA_CLASS = (
    "block w-full rounded-2xl border-slate-200 px-4 py-3 text-sm "
    "focus:border-emerald-500 focus:ring-emerald-500"
)

SELECT_CLASS = (
    "block w-full rounded-2xl border-slate-200 px-4 py-3 text-sm "
    "focus:border-emerald-500 focus:ring-emerald-500"
)


class StyledFormMixin:
    def apply_tailwind_classes(self):
        for field in self.fields.values():
            widget = field.widget
            base_class = INPUT_CLASS
            if isinstance(widget, forms.Textarea):
                base_class = TEXTAREA_CLASS
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                base_class = SELECT_CLASS

            widget.attrs["class"] = base_class


class OrderForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            "client_name",
            "client_phone",
            "source",
            "status",
            "payment_method",
            "subtotal",
            "discount",
            "delivery_fee",
            "total_amount",
            "notes",
        ]
        labels = {
            "client_name": "اسم العميل",
            "client_phone": "رقم الهاتف",
            "source": "المصدر",
            "status": "الحالة",
            "payment_method": "طريقة الدفع",
            "subtotal": "المجموع الفرعي",
            "discount": "الخصم",
            "delivery_fee": "رسوم التوصيل",
            "total_amount": "الإجمالي النهائي",
            "notes": "ملاحظات",
        }
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_tailwind_classes()
        self.fields["client_phone"].required = False
        self.fields["notes"].required = False

        for name in ("subtotal", "discount", "delivery_fee", "total_amount"):
            self.fields[name].required = False
            self.fields[name].widget.attrs["placeholder"] = "0.00"

    def clean(self):
        cleaned_data = super().clean()
        for name in ("subtotal", "discount", "delivery_fee", "total_amount"):
            if cleaned_data.get(name) is None:
                cleaned_data[name] = 0
        return cleaned_data


class OrderFilterForm(StyledFormMixin, forms.Form):
    date_from = forms.DateField(
        required=False,
        label="من تاريخ",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    date_to = forms.DateField(
        required=False,
        label="إلى تاريخ",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    status = forms.ChoiceField(required=False, label="الحالة", choices=[("", "كل الحالات"), *Order.STATUS_CHOICES])
    payment_method = forms.ChoiceField(
        required=False,
        label="طريقة الدفع",
        choices=[("", "كل طرق الدفع"), *Order.PAYMENT_METHOD_CHOICES],
    )
    payment_status = forms.ChoiceField(
        required=False,
        label="حالة الدفع",
        choices=[("", "كل حالات الدفع"), *Order.PAYMENT_STATUS_CHOICES],
    )
    source = forms.ChoiceField(required=False, label="المصدر", choices=[("", "كل المصادر"), *Order.SOURCE_CHOICES])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_tailwind_classes()


class OrderPaymentForm(StyledFormMixin, forms.ModelForm):
    payment_date = forms.DateTimeField(
        label="تاريخ الدفع",
        initial=timezone.now,
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        input_formats=["%Y-%m-%dT%H:%M"],
    )

    class Meta:
        model = OrderPayment
        fields = ["amount", "payment_method", "payment_date", "note"]
        labels = {
            "amount": "المبلغ",
            "payment_method": "طريقة الدفع",
            "note": "ملاحظة",
        }
        widgets = {
            "note": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_tailwind_classes()
        self.fields["note"].required = False

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount <= 0:
            raise forms.ValidationError("يجب أن يكون مبلغ الدفع أكبر من صفر.")
        return amount
