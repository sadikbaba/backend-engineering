from django.test import TestCase
from django.contrib.auth import get_user_model


class TestJWTAuth(TestCase):
    def test_jwt_registration_creates_user(self):
        body = {"username": "testuser", "password": "StrongPass123!"}

        response = self.client.post("/api/accounts/jwt/register/", body)

        self.assertEqual(response.status_code, 201)

    def test_jwt_registration_rejects_missing_username(self):
        body = {"password": "StrongPass123!"}
        response = self.client.post("/api/accounts/jwt/register/", body)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(get_user_model().objects.count(), 0)

    def test_jwt_registration_rejects_missing_password(self):
        body = {"username": "testuser"}

        response = self.client.post("/api/accounts/jwt/register/", body)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(get_user_model().objects.count(), 0)

    def test_jwt_registration_hashes_password(self):
        body = {"username": "testuser", "password": "StrongPass123!"}
        response = self.client.post("/api/accounts/jwt/register/", body)
        user = get_user_model().objects.get(username="testuser")

        self.assertEqual(response.status_code, 201)
        self.assertTrue(user.check_password(body["password"]))
        self.assertNotEqual(user.password, body["password"])
