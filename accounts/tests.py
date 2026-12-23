from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group


User = get_user_model()


class AccountTests(TestCase):

    def setUp(self):
        """Create a user for tests that require an existing account."""
        self.user = User.objects.create_user(
            username="testbuyer",
            email="buyer@example.com",
            password="SecureTestPassword!482"
        )

    def test_user_can_register(self):
        """Check that a new buyer can register successfully."""
        response = self.client.post(
            reverse("register"),
            {
                "username": "newbuyer",
                "email": "newbuyer@example.com",
                "first_name": "New",
                "last_name": "Buyer",
                "password1": "SecureTestPassword!482",
                "password2": "SecureTestPassword!482",
                "role": "buyer",
            }
        )

        self.assertEqual(response.status_code, 302)

        # Confirm that the new user account was created.
        new_user = User.objects.get(email="newbuyer@example.com")

        # Confirm that the buyer was not added to the Vendors group.
        self.assertFalse(
            new_user.groups.filter(name="Vendors").exists()
        )

        self.assertTrue(
            User.objects.filter(email="newbuyer@example.com").exists()
        )

    def test_vendor_can_register(self):
        """Check that a new vendor is assigned to the Vendors group."""
        response = self.client.post(
            reverse("register"),
            {
                "username": "newvendor",
                "email": "newvendor@example.com",
                "first_name": "New",
                "last_name": "Vendor",
                "password1": "SecureTestPassword!482",
                "password2": "SecureTestPassword!482",
                "role": "vendor",
            }
        )

        self.assertEqual(response.status_code, 302)

        # Retrieve the newly registered vendor.
        new_vendor = User.objects.get(email="newvendor@example.com")

        # Confirm that the vendor belongs to the Vendors group.
        self.assertTrue(
            new_vendor.groups.filter(name="Vendors").exists()
        )

    def test_password_is_hashed(self):
        self.assertNotEqual(
            self.user.password,
            "SecureTestPassword!482"
        )
        self.assertTrue(
            self.user.check_password("SecureTestPassword!482")
        )

    def test_user_can_login_with_email(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "buyer@example.com",
                "password": "SecureTestPassword!482",
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)

    def test_user_can_logout(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("logout"))

        self.assertEqual(response.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_user_can_become_vendor(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("become_vendor"))

        vendor_group = Group.objects.get(name="Vendors")

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            self.user.groups.filter(id=vendor_group.id).exists()
        )

    def test_unauthenticated_user_cannot_become_vendor(self):
        response = self.client.post(reverse("become_vendor"))

        self.assertEqual(response.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)
