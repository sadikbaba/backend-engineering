from django.contrib.auth import get_user_model
from django.test import TestCase


class TestProtectedEndpoint(TestCase):
    def setUp(self):
        self.password = "StrongPass123"
        self.user = get_user_model().objects.create_user(
            username="testuser", password=self.password
        )
    def test_protected_endpoint_accepts_valid_access_token(self):

        body = {"username": self.user.username, "password": self.password}
        login_response = self.client.login("/api/accounts/jwt/login/", body)

        access = login_response.json().get('access')

        headers = {"Authorization": f"Bearer {access}"}
        response  = self.client.get("/api/accounts/jwt/me/", headers=headers )

        self.assertEqual(response.status_code, 200)

    def test_protected_endpoint_denies_unauthenticated_access(self):
        access = "invalid token access"

        headers = {"Authorization": f"Bearer {access}"}
        response  = self.client.get("/api/accounts/jwt/me/", headers=headers )

        self.assertEqual(response.status_code, 401)