from django.test import TestCase
from django.urls import reverse

from accounts_app.models import User


class TestProfileView(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="test@test.com",
            password="test",
            first_name="John",
            last_name="Doe",
            occupation="Developer",
        )
        self.client.force_login(self.user)

    def test_get(self):
        """Test that profile page loads correctly"""
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)

        context = response.context
        self.assertEqual(context["user"].first_name, "John")
        self.assertEqual(context["user"].last_name, "Doe")
        self.assertEqual(context["user"].occupation, "Developer")

    def test_post_update_profile(self):
        """Test that user can update profile information"""
        response = self.client.post(
            reverse("home"),
            {
                "first_name": "Jane",
                "last_name": "Sample",
                "occupation": "Designer",
            },
        )

        self.assertEqual(response.status_code, 200)

        context = response.context
        self.assertEqual(context["user"].first_name, "Jane")
        self.assertEqual(context["user"].last_name, "Sample")
        self.assertEqual(context["user"].occupation, "Designer")

        # validate no errors in form
        self.assertFalse(context["form"].errors)

    def test_post_update_profile_with_occupation(self):
        """Test that occupation field can be updated"""
        response = self.client.post(
            reverse("home"),
            {
                "first_name": "John",
                "last_name": "Doe",
                "occupation": "Manager",
            },
        )

        self.assertEqual(response.status_code, 200)

        # Refresh user from database
        self.user.refresh_from_db()
        self.assertEqual(self.user.occupation, "Manager")

    def test_post_update_profile_requires_login(self):
        """Test that profile update requires login"""
        self.client.logout()
        response = self.client.post(
            reverse("home"),
            {
                "first_name": "Jane",
                "last_name": "Sample",
                "occupation": "Designer",
            },
        )
        # Should redirect to login
        self.assertEqual(response.status_code, 302)

    def test_profile_form_includes_all_fields(self):
        """Test that profile form includes all required fields"""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        
        # Check that form has all fields
        form = response.context["form"]
        self.assertIn("first_name", form.fields)
        self.assertIn("last_name", form.fields)
        self.assertIn("occupation", form.fields)