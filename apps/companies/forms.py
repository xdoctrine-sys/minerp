from django import forms

from .models import Company


class CreateCompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name"]
        labels = {
            "name": "اسم الشركة",
        }
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "placeholder": "مثال: مؤسسة خالد للتجارة",
                }
            ),
        }
