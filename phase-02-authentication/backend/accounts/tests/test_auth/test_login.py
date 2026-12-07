from django.test import TestCase
from django.contrib.auth import get_user_model


class TestLogin(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="loginuser", password="StrongPass123!"
        )

    def test_jwt_login_returns_tokens(self):

        body = {"username": "loginuser", "password": "StrongPass123!"}
        response = self.client.post("/api/accounts/jwt/login/", body)

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_jwt_invalid_login(self):
        body = {"username": "loginuser", "password": "wrongpassword"}

        response = self.client.post("/api/accounts/jwt/login/", body)

        self.assertEqual(response.status_code, 401)
        self.assertIn("detail", response.data)
        self.assertNotIn("access", response.data)
        self.assertNotIn("refresh", response.data)
