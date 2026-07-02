from django import forms
from django.utils import timezone

from .models import Expense, ExpenseCategory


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


class ExpenseForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Expense
        fields = [
            "date",
            "amount",
            "category",
            "payment_method",
            "description",
            "receipt_file",
            "status",
        ]
        labels = {
            "date": "التاريخ",
            "amount": "المبلغ",
            "category": "التصنيف",
            "payment_method": "طريقة الدفع",
            "description": "الوصف",
            "receipt_file": "ملف الإيصال",
            "status": "الحالة",
        }
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        company = kwargs.pop("company", None)
        super().__init__(*args, **kwargs)
        self.apply_tailwind_classes()
        self.fields["description"].required = False
        self.fields["receipt_file"].required = False
        self.fields["date"].initial = self.initial.get("date") or timezone.localdate()
        self.fields["amount"].widget.attrs["placeholder"] = "0.00"
        if company is not None:
            self.fields["category"].queryset = ExpenseCategory.objects.filter(company=company, is_active=True).order_by("name")

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount <= 0:
            raise forms.ValidationError("يجب أن يكون مبلغ المصروف أكبر من صفر.")
        return amount


class ExpenseFilterForm(StyledFormMixin, forms.Form):
    category = forms.ModelChoiceField(
        required=False,
        queryset=ExpenseCategory.objects.none(),
        empty_label="كل التصنيفات",
        label="التصنيف",
    )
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

    def __init__(self, *args, **kwargs):
        company = kwargs.pop("company", None)
        super().__init__(*args, **kwargs)
        self.apply_tailwind_classes()
        if company is not None:
            self.fields["category"].queryset = ExpenseCategory.objects.filter(company=company, is_active=True).order_by("name")
