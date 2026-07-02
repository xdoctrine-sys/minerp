from django import forms
from django.utils import timezone

from .models import TreasuryTransaction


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


class TreasuryFilterForm(StyledFormMixin, forms.Form):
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
        super().__init__(*args, **kwargs)
        self.apply_tailwind_classes()


class TreasuryTransactionForm(StyledFormMixin, forms.ModelForm):
    TYPE_CHOICES = [
        (TreasuryTransaction.TYPE_DEPOSIT, "إيداع"),
        (TreasuryTransaction.TYPE_WITHDRAWAL, "سحب"),
        (TreasuryTransaction.TYPE_ADJUSTMENT, "تسوية"),
    ]
    DIRECTION_CHOICES = [
        (TreasuryTransaction.DIRECTION_IN, "داخل"),
        (TreasuryTransaction.DIRECTION_OUT, "خارج"),
    ]

    type = forms.ChoiceField(label="نوع المعاملة", choices=TYPE_CHOICES)
    direction = forms.ChoiceField(label="اتجاه الحركة", choices=DIRECTION_CHOICES)
    date = forms.DateTimeField(
        label="التاريخ والوقت",
        initial=timezone.now,
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        input_formats=["%Y-%m-%dT%H:%M"],
    )

    class Meta:
        model = TreasuryTransaction
        fields = ["type", "direction", "amount", "date", "description"]
        labels = {
            "amount": "المبلغ",
            "description": "الوصف",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_tailwind_classes()
        self.fields["description"].required = False
        self.fields["amount"].widget.attrs["placeholder"] = "0.00"

        if not self.is_bound:
            dt = timezone.localtime()
            self.initial["date"] = dt.strftime("%Y-%m-%dT%H:%M")
            self.initial["direction"] = TreasuryTransaction.DIRECTION_IN

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount <= 0:
            raise forms.ValidationError("يجب أن يكون المبلغ أكبر من صفر.")
        return amount
