from django.test import TestCase
from django.urls import reverse

from accounts_app.models import User


class TestSignInView(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="test@test.com",
            password="testpassword123",
            first_name="John",
            last_name="Doe",
            occupation="Developer"
        )

    def test_get_sign_in_page(self):
        """Test that sign in page loads correctly"""
        response = self.client.get(reverse("sign_in"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sign in")

    def test_sign_in_with_valid_credentials(self):
        """Test that user can sign in with valid email and password"""
        response = self.client.post(
            reverse("sign_in"),
            {
                "email": "test@test.com",
                "password": "testpassword123",
            },
        )
        self.assertEqual(response.status_code, 302)  # Redirect after login
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_sign_in_with_invalid_credentials(self):
        """Test that sign in fails with invalid credentials"""
        response = self.client.post(
            reverse("sign_in"),
            {
                "email": "test@test.com",
                "password": "wrongpassword",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertContains(response, "Invalid email or password")

    def test_sign_in_with_nonexistent_user(self):
        """Test that sign in fails with nonexistent user"""
        response = self.client.post(
            reverse("sign_in"),
            {
                "email": "nonexistent@test.com",
                "password": "testpassword123",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertContains(response, "Invalid email or password")

    def test_authenticated_user_redirected_from_sign_in(self):
        """Test that authenticated user is redirected from sign in page"""
        self.client.force_login(self.user)
        response = self.client.get(reverse("sign_in"))
        self.assertEqual(response.status_code, 302)  # Redirect to home

