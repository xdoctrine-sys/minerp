import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create or update the deployment superuser from environment variables."

    def handle(self, *args, **options):
        username = (
            os.environ.get("DJANGO_SUPERUSER_USERNAME", "").strip()
            or os.environ.get("ADMIN_USERNAME", "").strip()
        )
        email = (
            os.environ.get("DJANGO_SUPERUSER_EMAIL", "").strip()
            or os.environ.get("ADMIN_EMAIL", "").strip()
        )
        password = (
            os.environ.get("DJANGO_SUPERUSER_PASSWORD", "").strip()
            or os.environ.get("ADMIN_PASSWORD", "").strip()
        )

        if not username and email:
            username = email.split("@", 1)[0].strip()

        if not password:
            self.stdout.write(self.style.WARNING("Skipping admin bootstrap: admin password env var is not set."))
            return

        if not username:
            self.stdout.write(self.style.WARNING("Skipping admin bootstrap: admin username/email env var is not set."))
            return

        if not email:
            email = f"{username}@example.com"

        user_model = get_user_model()
        user, created = user_model.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "is_staff": True,
                "is_superuser": True,
            },
        )

        updated_fields = []
        if user.email != email:
            user.email = email
            updated_fields.append("email")
        if not user.is_staff:
            user.is_staff = True
            updated_fields.append("is_staff")
        if not user.is_superuser:
            user.is_superuser = True
            updated_fields.append("is_superuser")

        user.set_password(password)
        updated_fields.append("password")
        user.save(update_fields=updated_fields)

        if created:
            self.stdout.write(self.style.SUCCESS(f"Superuser created: {username}"))
        else:
            self.stdout.write(self.style.SUCCESS(f"Superuser updated: {username}"))
