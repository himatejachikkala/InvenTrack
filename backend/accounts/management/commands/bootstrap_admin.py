import os

from django.contrib.auth import get_user_model
from django.core.management import BaseCommand, CommandError
from django.contrib.auth.password_validation import validate_password


class Command(BaseCommand):
    help = "Create or update the InvenTrack production administrator from environment variables."

    def handle(self, *args, **options):
        username = os.environ.get("INVENTRACK_ADMIN_USERNAME", "").strip()
        email = os.environ.get("INVENTRACK_ADMIN_EMAIL", "").strip()
        password = os.environ.get("INVENTRACK_ADMIN_PASSWORD", "")

        if not username and not email and not password:
            self.stdout.write("Admin bootstrap variables are not set; skipping.")
            return

        if not username or not email or not password:
            raise CommandError(
                "Set INVENTRACK_ADMIN_USERNAME, INVENTRACK_ADMIN_EMAIL, "
                "and INVENTRACK_ADMIN_PASSWORD together."
            )

        User = get_user_model()
        user, created = User.objects.get_or_create(
            **{User.USERNAME_FIELD: username},
            defaults={"email": email} if User.USERNAME_FIELD != "email" else {},
        )

        validate_password(password, user)
        user.email = email
        user.is_active = True
        user.is_staff = True
        user.is_superuser = True
        user.set_password(password)
        user.save()

        action = "created" if created else "updated"
        self.stdout.write(self.style.SUCCESS(
            f"Production administrator account {action} successfully."
        ))
