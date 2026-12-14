
from django.contrib.auth.models import User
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

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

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

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_products_api_requires_authentication(self):
        response = self.client.get("/api/products/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_dashboard_requires_authentication(self):
        response = self.client.get("/api/inventory/dashboard/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_authenticated_user_can_access_dashboard(self):
        token = Token.objects.create(user=self.user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        response = self.client.get("/api/inventory/dashboard/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_logout_revokes_token(self):
        token = Token.objects.create(user=self.user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        response = self.client.post("/api/auth/logout/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertFalse(
            Token.objects.filter(user=self.user).exists()
        )

        dashboard_response = self.client.get(
            "/api/inventory/dashboard/"
        )

        self.assertEqual(
            dashboard_response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
