import os
from io import StringIO
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from rest_framework import status


class AuthenticationTests(APITestCase):

    def setUp(self):
        self.username = "inventrack_test_admin"
        self.password = "TestPassword@12345"

        self.user = User.objects.create_user(
            username=self.username,
            password=self.password
        )

    def test_login_returns_token(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "username": self.username,
                "password": self.password,
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)
        self.assertEqual(response.data["username"], self.username)

    def test_invalid_login_is_rejected(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "username": self.username,
                "password": "WrongPassword",
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_products_api_requires_authentication(self):
        response = self.client.get("/api/products/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_dashboard_requires_authentication(self):
        response = self.client.get("/api/inventory/dashboard/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_access_dashboard(self):
        token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        response = self.client.get("/api/inventory/dashboard/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

from rest_framework.authtoken.models import Token

    def test_demo_account_can_read_but_cannot_write_products(self):
        demo = User.objects.create_user(
            username="inventrack_demo",
            password="DemoPassword@12345"
        )
        token = Token.objects.create(user=demo)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

        read_response = self.client.get("/api/products/")
        self.assertEqual(read_response.status_code, status.HTTP_200_OK)

        write_response = self.client.post(
            "/api/products/",
            {"name": "Blocked Demo Product", "price": "10.00"},
            format="json"
        )
        self.assertEqual(write_response.status_code, status.HTTP_403_FORBIDDEN)

    def test_demo_account_cannot_adjust_stock(self):
        demo = User.objects.create_user(
            username="inventrack_demo",
            password="DemoPassword@12345"
        )
        token = Token.objects.create(user=demo)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

        response = self.client.post(
            "/api/inventory/adjustments/",
            {"stock": 1, "movement_type": "IN", "quantity": 1, "reason": "demo"},
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_logout_revokes_token(self):
        token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        response = self.client.post("/api/auth/logout/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(Token.objects.filter(user=self.user).exists())

        dashboard_response = self.client.get("/api/inventory/dashboard/")
        self.assertEqual(
            dashboard_response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    @patch.dict(os.environ, {
        "INVENTRACK_ADMIN_BOOTSTRAP_ENABLED": "false",
        "INVENTRACK_ADMIN_USERNAME": "bootstrap_must_not_run",
        "INVENTRACK_ADMIN_EMAIL": "bootstrap@example.com",
        "INVENTRACK_ADMIN_PASSWORD": "A-Long-Random-Test-Password-123!",
    })
    def test_admin_bootstrap_does_not_run_without_explicit_opt_in(self):
        output = StringIO()
        call_command("bootstrap_admin", stdout=output)
        self.assertFalse(
            User.objects.filter(username="bootstrap_must_not_run").exists()
        )
        self.assertIn("disabled", output.getvalue().lower())
