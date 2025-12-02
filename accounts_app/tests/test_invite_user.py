from django.test import TestCase
from django.urls import reverse
from django.core import mail
from django.utils import timezone
from datetime import timedelta

from accounts_app.models import User, UserInvitation


class TestInviteUserView(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="test@test.com",
            password="testpassword123",
            first_name="John",
            last_name="Doe",
            occupation="Developer"
        )
        self.client.force_login(self.user)

    def test_get_invite_user_requires_login(self):
        """Test that invite user view requires login"""
        self.client.logout()
        response = self.client.get(reverse("invite_user"))
        # Should redirect to login
        self.assertEqual(response.status_code, 302)

    def test_post_invite_user_with_valid_email(self):
        """Test that user can invite another user with valid email"""
        response = self.client.post(
            reverse("invite_user"),
            {
                "email": "newuser@test.com",
            },
        )
        self.assertEqual(response.status_code, 200)
        
        # Check that invitation was created
        invitation = UserInvitation.objects.get(email="newuser@test.com")
        self.assertEqual(invitation.invited_by, self.user)
        self.assertIsNotNone(invitation.id)
        
        # Check that email was sent
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["newuser@test.com"])

    def test_post_invite_user_with_invalid_email(self):
        """Test that invite fails with invalid email"""
        response = self.client.post(
            reverse("invite_user"),
            {
                "email": "invalid-email",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(UserInvitation.objects.filter(email="invalid-email").exists())

    def test_post_invite_user_replaces_existing_invitation(self):
        """Test that inviting same email again replaces existing invitation"""
        # Create first invitation
        invitation1 = UserInvitation.objects.create(
            email="existing@test.com",
            invited_by=self.user
        )
        old_id = invitation1.id
        
        # Invite again
        response = self.client.post(
            reverse("invite_user"),
            {
                "email": "existing@test.com",
            },
        )
        self.assertEqual(response.status_code, 200)
        
        # Check that old invitation was deleted and new one created
        self.assertFalse(UserInvitation.objects.filter(id=old_id).exists())
        new_invitation = UserInvitation.objects.get(email="existing@test.com")
        self.assertNotEqual(new_invitation.id, old_id)

    def test_invitation_has_expiration_date(self):
        """Test that invitation has proper expiration date"""
        response = self.client.post(
            reverse("invite_user"),
            {
                "email": "newuser@test.com",
            },
        )
        self.assertEqual(response.status_code, 200)
        
        invitation = UserInvitation.objects.get(email="newuser@test.com")
        self.assertIsNotNone(invitation.expires_at)
        # Should expire in 7 days (as per settings)
        expected_expiry = timezone.now() + timedelta(days=7)
        # Allow 1 minute difference for test execution time
        self.assertAlmostEqual(
            invitation.expires_at.timestamp(),
            expected_expiry.timestamp(),
            delta=60
        )

