from django.test import TestCase
from django.test import Client

from users.models import User


class RegisterTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_register_success(self):
        resp = self.client.post(
            "/api/auth/register",
            data={"username": "alice", "password": "StrongPass123"},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 201)
        self.assertIn("token", resp.json())
        self.assertEqual(len(resp.json()["token"]), 256)

    def test_register_duplicate_username_fails(self):
        User.objects.create_user(username="bob", password="StrongPass123")
        resp = self.client.post(
            "/api/auth/register",
            data={"username": "bob", "password": "AnotherPass123"},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 400)


class LoginTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="carol", password="StrongPass123")

    def test_login_success(self):
        resp = self.client.post(
            "/api/auth/login",
            data={"username": "carol", "password": "StrongPass123"},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn("token", resp.json())

    def test_login_wrong_password_fails(self):
        resp = self.client.post(
            "/api/auth/login",
            data={"username": "carol", "password": "WrongPass"},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 401)


class MeTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="dave", password="StrongPass123")
        self.user.regenerate_token()

    def test_me_with_valid_token(self):
        resp = self.client.get(
            "/api/auth/me", HTTP_AUTHORIZATION=f"Bearer {self.user.auth_token}"
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["username"], "dave")

    def test_me_without_token_fails(self):
        resp = self.client.get("/api/auth/me")
        self.assertEqual(resp.status_code, 401)
