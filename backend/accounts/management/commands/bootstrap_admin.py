import os

from django.contrib.auth import get_user_model
from django.core.management import BaseCommand, CommandError, call_command
from django.contrib.auth.password_validation import validate_password


class Command(BaseCommand):
    help = "Explicitly opt-in production administrator bootstrap command."

    def handle(self, *args, **options):
        # The existing one-time Render bootstrap hook also provisions the
        # separately guarded demo account when its own opt-in flag is enabled.
        call_command("bootstrap_demo")

        enabled = os.environ.get("INVENTRACK_ADMIN_BOOTSTRAP_ENABLED", "").lower()
        if enabled != "true":
            self.stdout.write(
                "Admin bootstrap is disabled; no account changes were made."
            )
            return

        username = os.environ.get("INVENTRACK_ADMIN_USERNAME", "").strip()
        email = os.environ.get("INVENTRACK_ADMIN_EMAIL", "").strip()
        password = os.environ.get("INVENTRACK_ADMIN_PASSWORD", "")

        if not username or not email or not password:
            raise CommandError(
                "When bootstrap is enabled, set INVENTRACK_ADMIN_USERNAME, "
                "INVENTRACK_ADMIN_EMAIL, and INVENTRACK_ADMIN_PASSWORD."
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
