"""Tests for store permissions, shopping cart, checkout, and reviews."""

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core import mail
from .models import (
    Store,
    Product,
    Order,
    OrderItem,
    Review,
    ReviewResponse,
)

User = get_user_model()


class StoreAndProductPermissionTests(TestCase):
    """Test vendor permissions for managing stores and products."""

    def setUp(self):
        """Create vendors, a buyer, stores, and products for permission
        tests."""

        # Create two separate vendors.
        self.vendor = User.objects.create_user(
            username="vendor1",
            email="vendor1@example.com",
            password="SecureTestPassword!482"
        )

        self.other_vendor = User.objects.create_user(
            username="vendor2",
            email="vendor2@example.com",
            password="SecureTestPassword!482"
        )

        # Create the Vendors group and assign both users.
        self.vendor_group, created = Group.objects.get_or_create(
            name="Vendors"
        )

        self.vendor.groups.add(self.vendor_group)
        self.other_vendor.groups.add(self.vendor_group)

        # Create a buyer who is not a vendor.
        self.buyer = User.objects.create_user(
            username="buyer",
            email="buyer@example.com",
            password="SecureTestPassword!482"
        )

        # Give each vendor their own store.
        self.store = Store.objects.create(
            owner=self.vendor,
            name="Vendor One Store",
            description="The first vendor's store."
        )

        self.other_store = Store.objects.create(
            owner=self.other_vendor,
            name="Vendor Two Store",
            description="The second vendor's store."
        )

        # Create a product belonging to the first vendor.
        self.product = Product.objects.create(
            store=self.store,
            name="Test Product",
            description="A test product.",
            price="100.00"
        )

        # Create a product belonging to the second vendor.
        self.other_product = Product.objects.create(
            store=self.other_store,
            name="Other Product",
            description="Another test product.",
            price="200.00"
        )

    def test_buyer_cannot_access_vendor_dashboard(self):
        """Check that buyers are redirected away from the vendor dashboard."""

        self.client.force_login(self.buyer)

        response = self.client.get(
            reverse("vendor_dashboard")
        )

        self.assertRedirects(response, reverse("home"))

    def test_vendor_dashboard_only_shows_own_stores(self):
        """Check that vendors only see their own stores on the dashboard."""

        self.client.force_login(self.vendor)

        response = self.client.get(
            reverse("vendor_dashboard")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Vendor One Store")
        self.assertNotContains(response, "Vendor Two Store")

    def test_vendor_can_create_store(self):
        """Check that a vendor can create a store under their ownership."""

        self.client.force_login(self.vendor)

        response = self.client.post(
            reverse("create_store"),
            {
                "name": "New Test Store",
                "description": "A newly created store."
            }
        )

        self.assertRedirects(
            response,
            reverse("vendor_dashboard")
        )

        new_store = Store.objects.get(name="New Test Store")

        self.assertEqual(new_store.owner, self.vendor)

    def test_buyer_cannot_create_store(self):
        """Check that buyers cannot create stores."""

        self.client.force_login(self.buyer)

        response = self.client.post(
            reverse("create_store"),
            {
                "name": "Unauthorized Store",
                "description": "This should not be created."
            }
        )

        self.assertRedirects(response, reverse("home"))

        self.assertFalse(
            Store.objects.filter(name="Unauthorized Store").exists()
        )

    def test_vendor_can_edit_own_store(self):
        """Check that a vendor can edit a store they own."""

        self.client.force_login(self.vendor)

        response = self.client.post(
            reverse("edit_store", args=[self.store.id]),
            {
                "name": "Updated Store Name",
                "description": "Updated description."
            }
        )

        self.assertRedirects(
            response,
            reverse("vendor_dashboard")
        )

        self.store.refresh_from_db()

        self.assertEqual(self.store.name, "Updated Store Name")

    def test_vendor_cannot_edit_another_vendors_store(self):
        """Check that vendors cannot edit stores owned by other vendors."""

        self.client.force_login(self.vendor)

        response = self.client.post(
            reverse("edit_store", args=[self.other_store.id]),
            {
                "name": "Unauthorized Change",
                "description": "This should not be saved."
            }
        )

        self.assertEqual(response.status_code, 404)

        self.other_store.refresh_from_db()

        self.assertEqual(
            self.other_store.name,
            "Vendor Two Store"
        )

    def test_vendor_can_create_product_in_own_store(self):
        """Check that a vendor can add a product to their own store."""

        self.client.force_login(self.vendor)

        response = self.client.post(
            reverse("create_product", args=[self.store.id]),
            {
                "name": "New Product",
                "description": "A newly created product.",
                "price": "150.00",
                "is_active": "on"
            }
        )

        self.assertRedirects(
            response,
            reverse("vendor_dashboard")
        )

        new_product = Product.objects.get(name="New Product")

        self.assertEqual(new_product.store, self.store)

    def test_vendor_cannot_create_product_in_another_vendors_store(self):
        """Check that vendors cannot add products to another vendor's store."""

        self.client.force_login(self.vendor)

        response = self.client.post(
            reverse("create_product", args=[self.other_store.id]),
            {
                "name": "Unauthorized Product",
                "description": "This should not be created.",
                "price": "150.00",
                "is_active": "on"
            }
        )

        self.assertEqual(response.status_code, 404)

        self.assertFalse(
            Product.objects.filter(
                name="Unauthorized Product"
            ).exists()
        )

    def test_vendor_cannot_edit_another_vendors_product(self):
        """Check that vendors cannot edit products owned by another vendor."""

        self.client.force_login(self.vendor)

        response = self.client.post(
            reverse("edit_product", args=[self.other_product.id]),
            {
                "name": "Unauthorized Product Edit",
                "description": "This should not be saved.",
                "price": "250.00",
                "is_active": "on"
            }
        )

        self.assertEqual(response.status_code, 404)

        self.other_product.refresh_from_db()

        self.assertEqual(
            self.other_product.name,
            "Other Product"
        )

    def test_vendor_cannot_delete_another_vendors_product(self):
        """Check that vendors cannot delete products owned by another
        vendor."""

        self.client.force_login(self.vendor)

        response = self.client.post(
            reverse("delete_product", args=[self.other_product.id])
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Product.objects.filter(
                id=self.other_product.id
            ).exists()
        )


class CartAndCheckoutTests(TestCase):
    """Test shopping cart operations and the checkout process."""

    def setUp(self):
        """Create a customer, vendor, store, and product for cart tests."""

        # Create the buyer who will test the shopping cart and checkout.
        self.customer = User.objects.create_user(
            username="cartbuyer",
            email="cartbuyer@example.com",
            password="SecureTestPassword!482"
        )

        # Create a separate vendor who owns the store and product.
        self.vendor = User.objects.create_user(
            username="cartvendor",
            email="cartvendor@example.com",
            password="SecureTestPassword!482"
        )

        self.store = Store.objects.create(
            owner=self.vendor,
            name="Test Store",
            description="A store for cart tests."
        )

        # This product belongs to the vendor, not the customer.
        self.product = Product.objects.create(
            store=self.store,
            name="Test Cake",
            description="A chocolate cake.",
            price="125.00"
        )

    def test_customer_can_add_product_to_cart(self):
        """Check that a customer can add a product to their cart."""

        response = self.client.post(
            reverse("add_to_cart", args=[self.product.id])
        )

        self.assertRedirects(response, reverse("cart_detail"))

        cart = self.client.session["cart"]

        self.assertEqual(cart[str(self.product.id)], 1)

    def test_adding_product_twice_increases_quantity(self):
        """Check that adding the same product twice increases its quantity."""

        self.client.post(
            reverse("add_to_cart", args=[self.product.id])
        )

        self.client.post(
            reverse("add_to_cart", args=[self.product.id])
        )

        cart = self.client.session["cart"]

        self.assertEqual(cart[str(self.product.id)], 2)

    def test_customer_can_update_cart_quantity(self):
        """Check that a customer can change a product's cart quantity."""

        self.client.post(
            reverse("add_to_cart", args=[self.product.id])
        )

        response = self.client.post(
            reverse("update_cart", args=[self.product.id]),
            {"quantity": "3"}
        )

        self.assertRedirects(response, reverse("cart_detail"))

        cart = self.client.session["cart"]

        self.assertEqual(cart[str(self.product.id)], 3)

    def test_invalid_quantity_does_not_update_cart(self):
        """Check that an invalid quantity leaves the cart unchanged."""

        self.client.post(
            reverse("add_to_cart", args=[self.product.id])
        )

        self.client.post(
            reverse("update_cart", args=[self.product.id]),
            {"quantity": "0"}
        )

        cart = self.client.session["cart"]

        self.assertEqual(cart[str(self.product.id)], 1)

    def test_customer_can_remove_product_from_cart(self):
        """Check that a customer can remove a product from their cart."""

        self.client.post(
            reverse("add_to_cart", args=[self.product.id])
        )

        response = self.client.post(
            reverse("remove_from_cart", args=[self.product.id])
        )

        self.assertRedirects(response, reverse("cart_detail"))

        cart = self.client.session["cart"]

        self.assertNotIn(str(self.product.id), cart)

    def test_checkout_creates_order_and_order_item(self):
        """Check that checkout creates an order with the correct order item."""

        self.client.force_login(self.customer)

        session = self.client.session
        session["cart"] = {
            str(self.product.id): 2
        }
        session.save()

        response = self.client.post(reverse("checkout"))

        order = Order.objects.get(customer=self.customer)

        self.assertRedirects(
            response,
            reverse("order_success", args=[order.id])
        )

        self.assertEqual(order.total_amount, 250.00)
        self.assertEqual(order.status, Order.Status.PENDING)

        order_item = OrderItem.objects.get(order=order)

        self.assertEqual(order_item.product, self.product)
        self.assertEqual(order_item.product_name, "Test Cake")
        self.assertEqual(order_item.unit_price, 125.00)
        self.assertEqual(order_item.quantity, 2)
        self.assertEqual(order_item.subtotal, 250.00)

    def test_successful_checkout_clears_cart(self):
        """Check that a successful checkout empties the shopping cart."""

        self.client.force_login(self.customer)

        session = self.client.session
        session["cart"] = {
            str(self.product.id): 1
        }
        session.save()

        self.client.post(reverse("checkout"))

        cart = self.client.session["cart"]

        self.assertEqual(cart, {})

    def test_unauthenticated_customer_cannot_checkout(self):
        """Check that checkout requires the customer to be logged in."""

        session = self.client.session
        session["cart"] = {
            str(self.product.id): 1
        }
        session.save()

        response = self.client.get(reverse("checkout"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_vendor_cannot_add_own_product_to_cart(self):
        """Check that a vendor cannot add their own product to their cart."""
        # Log in as the vendor who owns the product.
        self.client.force_login(self.vendor)

        response = self.client.post(
            reverse("add_to_cart", args=[self.product.id])
        )

        self.assertRedirects(response, reverse("cart_detail"))

        # The vendor's product must not be added to the cart.
        cart = self.client.session.get("cart", {})
        self.assertNotIn(str(self.product.id), cart)

    def test_vendor_cannot_update_own_product_quantity(self):
        """Check that a vendor cannot change the cart quantity of their
        own product."""

        self.client.force_login(self.vendor)

        # Simulate an existing cart containing the vendor's product.
        session = self.client.session
        session["cart"] = {
            str(self.product.id): 1
        }
        session.save()

        self.client.post(
            reverse("update_cart", args=[self.product.id]),
            {"quantity": "3"}
        )

        # The attempted quantity change must be rejected.
        cart = self.client.session["cart"]
        self.assertEqual(cart[str(self.product.id)], 1)

    def test_vendor_own_product_is_removed_from_existing_cart(self):
        """Check that a vendor's own product is removed from their
        existing cart."""

        self.client.force_login(self.vendor)

        # Simulate a product added before the buyer became a vendor.
        session = self.client.session
        session["cart"] = {
            str(self.product.id): 2
        }
        session.save()

        self.client.get(reverse("cart_detail"))

        # Viewing the cart must remove the vendor's own product.
        cart = self.client.session["cart"]
        self.assertNotIn(str(self.product.id), cart)

    def test_vendor_cannot_checkout_own_product(self):
        """Check that a vendor cannot purchase their own product."""

        self.client.force_login(self.vendor)

        # Simulate an existing cart containing the vendor's product.
        session = self.client.session
        session["cart"] = {
            str(self.product.id): 1
        }
        session.save()

        response = self.client.post(reverse("checkout"))

        self.assertRedirects(response, reverse("cart_detail"))

        # No order should be created for the vendor's own product.
        self.assertFalse(
            Order.objects.filter(customer=self.vendor).exists()
        )

        # The prohibited product should be removed from the cart.
        cart = self.client.session["cart"]
        self.assertNotIn(str(self.product.id), cart)

    def test_vendor_can_purchase_another_vendors_product(self):
        """Check that a vendor can purchase a product from another vendor."""

        self.client.force_login(self.vendor)

        # Create another vendor and a product belonging to their store.
        other_vendor = User.objects.create_user(
            username="another_vendor",
            email="anothervendor@example.com",
            password="SecureTestPassword!482"
        )

        other_store = Store.objects.create(
            owner=other_vendor,
            name="Another Store",
            description="Another vendor's store."
        )

        other_product = Product.objects.create(
            store=other_store,
            name="Vanilla Cake",
            description="A vanilla cake.",
            price="150.00"
        )

        # Add the other vendor's product to the cart.
        session = self.client.session
        session["cart"] = {
            str(other_product.id): 1
        }
        session.save()

        response = self.client.post(reverse("checkout"))

        # The vendor should be able to complete this purchase.
        order = Order.objects.get(customer=self.vendor)

        self.assertRedirects(
            response,
            reverse("order_success", args=[order.id])
        )

        self.assertEqual(order.total_amount, 150.00)

        self.assertTrue(
            OrderItem.objects.filter(
                order=order,
                product=other_product
            ).exists()
        )

    def test_checkout_sends_itemised_invoice_email(self):
        """Check that checkout emails the customer an itemised invoice."""

        self.client.force_login(self.customer)

        # Add two units of the test product to the shopping cart.
        session = self.client.session
        session["cart"] = {
            str(self.product.id): 2
        }
        session.save()

        # Complete checkout.
        response = self.client.post(reverse("checkout"))

        # Retrieve the order created during checkout.
        order = Order.objects.get(customer=self.customer)

        # Confirm that checkout completed successfully.
        self.assertRedirects(
            response,
            reverse("order_success", args=[order.id])
        )

        # Confirm that an invoice email was sent to the customer.
        self.assertEqual(len(mail.outbox), 1)

        email = mail.outbox[0]

        self.assertEqual(
            email.to,
            [self.customer.email]
        )

        # Confirm that the email subject identifies the order.
        self.assertIn(str(order.id), email.subject)
        self.assertIn("Invoice", email.subject)

        # Confirm that the invoice contains the itemised purchase details.
        self.assertIn("Test Cake", email.body)
        self.assertIn("    2 R", email.body)
        self.assertIn("125.00", email.body)
        self.assertIn("250.00", email.body)

        # Confirm that the order total is correct.
        self.assertEqual(order.total_amount, 250.00)


class ReviewAndResponseTests(TestCase):
    """Test customer reviews and vendor responses."""

    def setUp(self):
        """Create buyers, vendors, stores, and products for review tests."""

        self.buyer = User.objects.create_user(
            username="reviewbuyer",
            email="reviewbuyer@example.com",
            password="SecureTestPassword!482"
        )

        self.vendor = User.objects.create_user(
            username="reviewvendor",
            email="reviewvendor@example.com",
            password="SecureTestPassword!482"
        )

        self.other_vendor = User.objects.create_user(
            username="otherreviewvendor",
            email="otherreviewvendor@example.com",
            password="SecureTestPassword!482"
        )

        self.vendor_group, created = Group.objects.get_or_create(
            name="Vendors"
        )

        self.vendor.groups.add(self.vendor_group)
        self.other_vendor.groups.add(self.vendor_group)

        self.store = Store.objects.create(
            owner=self.vendor,
            name="Review Test Store",
            description="A store for review tests."
        )

        self.other_store = Store.objects.create(
            owner=self.other_vendor,
            name="Other Review Store",
            description="Another store for review tests."
        )

        self.product = Product.objects.create(
            store=self.store,
            name="Review Cake",
            description="A cake for review tests.",
            price="150.00"
        )

        self.other_product = Product.objects.create(
            store=self.other_store,
            name="Other Review Cake",
            description="Another cake.",
            price="200.00"
        )

    def test_customer_can_submit_review(self):
        """Check that a customer can submit a review for a product."""

        self.client.force_login(self.buyer)

        response = self.client.post(
            reverse("add_review", args=[self.product.id]),
            {
                "rating": 5,
                "comment": "Excellent product!"
            }
        )

        self.assertRedirects(
            response,
            reverse("product_detail", args=[self.product.id])
        )

        review = Review.objects.get(
            customer=self.buyer,
            product=self.product
        )

        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, "Excellent product!")
        self.assertFalse(review.is_verified)

    def test_review_is_verified_after_completed_purchase(self):
        """Check that a review is verified after a completed purchase."""

        order = Order.objects.create(
            customer=self.buyer,
            status=Order.Status.COMPLETED,
            total_amount="150.00"
        )

        OrderItem.objects.create(
            order=order,
            product=self.product,
            product_name=self.product.name,
            unit_price=self.product.price,
            quantity=1
        )

        self.client.force_login(self.buyer)

        self.client.post(
            reverse("add_review", args=[self.product.id]),
            {
                "rating": 5,
                "comment": "Purchased and enjoyed it!"
            }
        )

        review = Review.objects.get(
            customer=self.buyer,
            product=self.product
        )

        self.assertTrue(review.is_verified)

    def test_customer_cannot_set_verified_status_manually(self):
        """Check that customers cannot manually mark their reviews as
        verified."""

        self.client.force_login(self.buyer)

        self.client.post(
            reverse("add_review", args=[self.product.id]),
            {
                "rating": 4,
                "comment": "Good product.",
                "is_verified": True
            }
        )

        review = Review.objects.get(
            customer=self.buyer,
            product=self.product
        )

        self.assertFalse(review.is_verified)

    def test_vendor_can_respond_to_own_product_review(self):
        """Check that a vendor can respond to a review of their own product."""

        review = Review.objects.create(
            customer=self.buyer,
            product=self.product,
            rating=5,
            comment="Excellent product."
        )

        self.client.force_login(self.vendor)

        response = self.client.post(
            reverse("respond_to_review", args=[review.id]),
            {
                "response": "Thank you for your feedback!"
            }
        )

        self.assertRedirects(
            response,
            reverse("product_detail", args=[self.product.id])
        )

        vendor_response = ReviewResponse.objects.get(review=review)

        self.assertEqual(vendor_response.vendor, self.vendor)
        self.assertEqual(
            vendor_response.response,
            "Thank you for your feedback!"
        )

    def test_vendor_cannot_respond_to_another_vendors_review(self):
        """Check that vendors cannot respond to another vendor's review."""

        review = Review.objects.create(
            customer=self.buyer,
            product=self.other_product,
            rating=4,
            comment="Another vendor's product."
        )

        self.client.force_login(self.vendor)

        response = self.client.post(
            reverse("respond_to_review", args=[review.id]),
            {
                "response": "Unauthorized response."
            }
        )

        self.assertEqual(response.status_code, 404)

        self.assertFalse(
            ReviewResponse.objects.filter(review=review).exists()
        )

    def test_buyer_cannot_respond_to_review(self):
        """Check that buyers cannot respond to customer reviews."""

        review = Review.objects.create(
            customer=self.buyer,
            product=self.product,
            rating=5,
            comment="A customer review."
        )

        self.client.force_login(self.buyer)

        response = self.client.post(
            reverse("respond_to_review", args=[review.id]),
            {
                "response": "Unauthorized response."
            }
        )

        self.assertRedirects(response, reverse("home"))

        self.assertFalse(
            ReviewResponse.objects.filter(review=review).exists()
        )

    def test_vendor_can_update_existing_response(self):
        """Check that a vendor can update their existing review response."""

        review = Review.objects.create(
            customer=self.buyer,
            product=self.product,
            rating=5,
            comment="A customer review."
        )

        ReviewResponse.objects.create(
            review=review,
            vendor=self.vendor,
            response="Original response."
        )

        self.client.force_login(self.vendor)

        self.client.post(
            reverse("respond_to_review", args=[review.id]),
            {
                "response": "Updated response."
            }
        )

        vendor_response = ReviewResponse.objects.get(review=review)

        self.assertEqual(
            vendor_response.response,
            "Updated response."
        )

        self.assertEqual(
            ReviewResponse.objects.filter(review=review).count(),
            1
        )
