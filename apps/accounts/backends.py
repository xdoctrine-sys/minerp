from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q


class EmailOrUsernameModelBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None:
            username = kwargs.get("username")

        if username is None or password is None:
            return None

        user_model = get_user_model()
        lookup_value = username.strip()
        if not lookup_value:
            return None

        try:
            user = user_model._default_manager.get(
                Q(username__iexact=lookup_value) | Q(email__iexact=lookup_value)
            )
        except user_model.DoesNotExist:
            user_model().set_password(password)
            return None
        except user_model.MultipleObjectsReturned:
            user = user_model._default_manager.filter(email__iexact=lookup_value).first()
            if user is None:
                user = user_model._default_manager.filter(username__iexact=lookup_value).first()

        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
