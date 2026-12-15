import os

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.password_validation import validate_password


class Command(BaseCommand):
    help = "Create or update the dedicated read-only InvenTrack demo account."

    def handle(self, *args, **options):
        if os.environ.get("INVENTRACK_DEMO_BOOTSTRAP_ENABLED", "").lower() != "true":
            self.stdout.write("Demo account bootstrap is disabled.")
            return

        password = os.environ.get("INVENTRACK_DEMO_PASSWORD", "")
        if not password:
            raise CommandError("INVENTRACK_DEMO_PASSWORD must be configured.")

        username = "inventrack_demo"
        user, _ = User.objects.get_or_create(username=username)
        validate_password(password, user=user)

        user.email = ""
        user.is_active = True
        user.is_staff = False
        user.is_superuser = False
        user.set_password(password)
        user.save()

        self.stdout.write(self.style.SUCCESS("Read-only demo account created or updated successfully."))
