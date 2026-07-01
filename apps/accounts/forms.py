from django.contrib.auth.forms import AuthenticationForm


class ERPAuthenticationForm(AuthenticationForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request=request, *args, **kwargs)
        self.fields["username"].label = "اسم المستخدم أو البريد الإلكتروني"
        self.fields["username"].widget.attrs.update(
            {
                "placeholder": "admin أو admin@kherp.me",
                "autofocus": True,
            }
        )
        self.fields["password"].widget.attrs.update(
            {
                "placeholder": "ادخل كلمة المرور",
            }
        )
