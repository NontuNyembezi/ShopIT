"""Tests for ShopIT's store, product, and vendor review API endpoints."""

from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Store, Product, Review, ReviewResponse
from io import BytesIO
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
import tempfile


User = get_user_model()


class StoreAPITests(APITestCase):
    """Test API authentication, permissions, retrieval, and product
    creation."""

    def setUp(self):
        """Create vendors, a buyer, stores, and products for API tests."""

        # Create two users who will act as vendors.
        self.vendor = User.objects.create_user(
            username="apivendor1",
            email="apivendor1@example.com",
            password="SecureTestPassword!482"
        )

        self.other_vendor = User.objects.create_user(
            username="apivendor2",
            email="apivendor2@example.com",
            password="SecureTestPassword!482"
        )

        # Create the Vendors group and assign both users to it.
        self.vendor_group, created = Group.objects.get_or_create(
            name="Vendors"
        )

        self.vendor.groups.add(self.vendor_group)
        self.other_vendor.groups.add(self.vendor_group)

        # Create a buyer who does not belong to the Vendors group.
        self.buyer = User.objects.create_user(
            username="apibuyer",
            email="apibuyer@example.com",
            password="SecureTestPassword!482"
        )

        # Give each vendor a separate store.
        self.store = Store.objects.create(
            owner=self.vendor,
            name="API Vendor One Store",
            description="The first vendor's API test store."
        )

        self.other_store = Store.objects.create(
            owner=self.other_vendor,
            name="API Vendor Two Store",
            description="The second vendor's API test store."
        )

        # Create a product for each store.
        self.product = Product.objects.create(
            store=self.store,
            name="API Test Product",
            description="A product for API testing.",
            price="100.00"
        )

        self.other_product = Product.objects.create(
            store=self.other_store,
            name="Other API Test Product",
            description="Another product for API testing.",
            price="200.00"
        )

    def test_unauthenticated_user_cannot_create_store(self):
        """Check that unauthenticated users cannot create stores through
        the API."""

        # No user is authenticated for this request.
        response = self.client.post(
            reverse("api_create_store"),
            {
                "name": "Unauthorised Store",
                "description": "This store should not be created."
            },
            format="json"
        )

        # The API should reject the request because authentication is required.
        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

        # Confirm that the store was not created.
        self.assertFalse(
            Store.objects.filter(name="Unauthorised Store").exists()
        )

    def test_buyer_cannot_create_store(self):
        """Check that authenticated buyers cannot create stores through
        the API."""

        # Authenticate as a buyer.
        self.client.force_authenticate(user=self.buyer)

        response = self.client.post(
            reverse("api_create_store"),
            {
                "name": "Buyer Store",
                "description": "A buyer should not be able to create this."
            },
            format="json"
        )

        # The buyer is authenticated but does not have vendor permissions.
        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertFalse(
            Store.objects.filter(name="Buyer Store").exists()
        )

    def test_vendor_can_create_store(self):
        """Check that an authenticated vendor can create a store through
        the API."""

        # Authenticate as a vendor.
        self.client.force_authenticate(user=self.vendor)

        response = self.client.post(
            reverse("api_create_store"),
            {
                "name": "New API Store",
                "description": "A store created through the API."
            },
            format="json"
        )

        # A successfully created resource should return HTTP 201.
        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        # Retrieve the newly created store from the database.
        new_store = Store.objects.get(name="New API Store")

        # Confirm that the API automatically assigned the logged-in vendor
        # as the store owner.
        self.assertEqual(new_store.owner, self.vendor)

    def test_unauthenticated_user_cannot_create_product(self):
        """Check that unauthenticated users cannot create products through
        the API."""

        # Attempt to add a product without authenticating.
        response = self.client.post(
            reverse("api_store_products", args=[self.store.id]),
            {
                "name": "Unauthorised Product",
                "description": "This product should not be created.",
                "price": "150.00"
            },
            format="json"
        )

        # Creating products requires authentication.
        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

        self.assertFalse(
            Product.objects.filter(
                name="Unauthorised Product"
            ).exists()
        )

    def test_buyer_cannot_create_product(self):
        """Check that authenticated buyers cannot create products
        through the API."""

        # Authenticate as a buyer.
        self.client.force_authenticate(user=self.buyer)

        response = self.client.post(
            reverse("api_store_products", args=[self.store.id]),
            {
                "name": "Buyer Product",
                "description": "A buyer should not create this product.",
                "price": "150.00"
            },
            format="json"
        )

        # The buyer is authenticated but is not a vendor.
        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertFalse(
            Product.objects.filter(name="Buyer Product").exists()
        )

    def test_vendor_can_create_product_in_own_store(self):
        """Check that a vendor can create a product in their own store
        through the API."""

        # Authenticate as the vendor who owns the store.
        self.client.force_authenticate(user=self.vendor)

        response = self.client.post(
            reverse("api_store_products", args=[self.store.id]),
            {
                "name": "New API Product",
                "description": "A product created through the API.",
                "price": "175.00"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        # Retrieve the new product and confirm its store association.
        new_product = Product.objects.get(name="New API Product")

        self.assertEqual(new_product.store, self.store)

    def test_vendor_cannot_create_product_in_another_vendors_store(self):
        """Check that a vendor cannot add products to another vendor's
        store."""

        # Authenticate as the first vendor.
        self.client.force_authenticate(user=self.vendor)

        # Attempt to add a product to the second vendor's store.
        response = self.client.post(
            reverse("api_store_products", args=[self.other_store.id]),
            {
                "name": "Unauthorised Product",
                "description": "This product should not be created.",
                "price": "200.00"
            },
            format="json"
        )

        # The API should reject the request because the store belongs
        # to a different vendor.
        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertFalse(
            Product.objects.filter(
                name="Unauthorised Product"
            ).exists()
        )

    def test_public_user_can_retrieve_vendor_stores(self):
        """Check that public users can retrieve stores belonging to a
        specific vendor."""

        # Retrieve the first vendor's stores without authentication.
        response = self.client.get(
            reverse("api_vendor_stores", args=[self.vendor.id])
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        # Confirm that the response contains the vendor's store.
        store_names = [
            store["name"] for store in response.data
        ]

        self.assertIn("API Vendor One Store", store_names)

        # Confirm that another vendor's store is not included.
        self.assertNotIn("API Vendor Two Store", store_names)

    def test_public_user_can_retrieve_products_in_store(self):
        """Check that public users can retrieve products belonging to a
        store."""

        # Retrieve products without authenticating.
        response = self.client.get(
            reverse("api_store_products", args=[self.store.id])
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        # Confirm that the product belonging to this store is returned.
        product_names = [
            product["name"] for product in response.data
        ]

        self.assertIn("API Test Product", product_names)

        # Confirm that products from another store are excluded.
        self.assertNotIn("Other API Test Product", product_names)

    def test_inactive_products_are_not_returned(self):
        """Check that inactive products are excluded from the public
        API response."""

        # Mark the existing product as inactive.
        self.product.is_active = False
        self.product.save()

        # Retrieve the store's products.
        response = self.client.get(
            reverse("api_store_products", args=[self.store.id])
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        # Inactive products should not appear in the API response.
        product_names = [
            product["name"] for product in response.data
        ]

        self.assertNotIn("API Test Product", product_names)

    def test_unauthenticated_user_cannot_retrieve_vendor_reviews(self):
        """Check that unauthenticated users cannot retrieve vendor reviews."""

        # Attempt to retrieve vendor reviews without logging in.
        response = self.client.get(
            reverse("api_vendor_reviews")
        )

        # The endpoint requires authentication.
        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_buyer_cannot_retrieve_vendor_reviews(self):
        """Check that authenticated buyers cannot retrieve vendor reviews."""

        # Authenticate as a buyer.
        self.client.force_authenticate(user=self.buyer)

        response = self.client.get(
            reverse("api_vendor_reviews")
        )

        # The buyer is authenticated but is not a vendor.
        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_vendor_can_only_retrieve_reviews_for_own_products(self):
        """Check that vendors only retrieve reviews for their own products."""

        # Create a review for the first vendor's product.
        own_review = Review.objects.create(
            customer=self.buyer,
            product=self.product,
            rating=5,
            comment="Excellent product!"
        )

        # Create a review for the second vendor's product.
        other_review = Review.objects.create(
            customer=self.buyer,
            product=self.other_product,
            rating=3,
            comment="An average product."
        )

        # Authenticate as the first vendor.
        self.client.force_authenticate(user=self.vendor)

        response = self.client.get(
            reverse("api_vendor_reviews")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        # Extract the review IDs returned by the API.
        review_ids = [
            review["id"] for review in response.data
        ]

        # The vendor should see their own product's review.
        self.assertIn(own_review.id, review_ids)

        # The vendor must not see another vendor's review.
        self.assertNotIn(other_review.id, review_ids)

    def test_vendor_review_response_is_included_in_api_data(self):
        """Check that the API includes a vendor's response with its review."""

        # Create a review for the vendor's product.
        review = Review.objects.create(
            customer=self.buyer,
            product=self.product,
            rating=5,
            comment="Excellent product!"
        )

        # Create the vendor's response to that review.
        ReviewResponse.objects.create(
            review=review,
            vendor=self.vendor,
            response="Thank you for your feedback!"
        )

        # Authenticate as the vendor.
        self.client.force_authenticate(user=self.vendor)

        response = self.client.get(
            reverse("api_vendor_reviews")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        # Find the review in the returned API data.
        returned_review = next(
            item for item in response.data
            if item["id"] == review.id
        )

        # Confirm that the nested vendor response is included.
        self.assertEqual(
            returned_review["response"]["response"],
            "Thank you for your feedback!"
        )

    @override_settings(MEDIA_ROOT=tempfile.mkdtemp())
    def test_vendor_can_upload_product_image(self):
        """Check that vendors can upload an image when creating a product."""

        # Create a temporary image in memory.
        image_buffer = BytesIO()

        Image.new(
            "RGB",
            (100, 100),
            color="red"
        ).save(image_buffer, format="JPEG")

        image_buffer.seek(0)

        # Wrap the image bytes in an uploaded file object.
        uploaded_image = SimpleUploadedFile(
            name="test_product.jpg",
            content=image_buffer.read(),
            content_type="image/jpeg"
        )

        # Authenticate as the vendor who owns the store.
        self.client.force_authenticate(user=self.vendor)

        # Submit product information together with the image.
        response = self.client.post(
            reverse("api_store_products", args=[self.store.id]),
            {
                "name": "Product With Image",
                "description": "A product with an uploaded image.",
                "price": "250.00",
                "image": uploaded_image
            },
            format="multipart"
        )

        # Confirm that the API successfully created the product.
        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        # Retrieve the product and verify that its image was saved.
        product = Product.objects.get(
            name="Product With Image"
        )

        self.assertTrue(product.image)
        self.assertTrue(product.image.name.startswith("products/"))

    def test_vendor_cannot_create_product_without_required_fields(self):
        """Check that the API rejects products missing required information."""

        # Authenticate as the vendor who owns the store.
        self.client.force_authenticate(user=self.vendor)

        # Submit a product without its required name and price.
        response = self.client.post(
            reverse("api_store_products", args=[self.store.id]),
            {
                "description": "A product with missing information."
            },
            format="json"
        )

        # The serializer should reject incomplete product information.
        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        # Confirm that the invalid product was not created.
        self.assertEqual(
            Product.objects.filter(
                description="A product with missing information."
            ).count(),
            0
        )

    def test_vendor_cannot_create_product_with_invalid_price(self):
        """Check that the API rejects products with a negative price."""

        # Authenticate as the vendor.
        self.client.force_authenticate(user=self.vendor)

        # Submit a product with a negative price.
        response = self.client.post(
            reverse("api_store_products", args=[self.store.id]),
            {
                "name": "Invalid Price Product",
                "description": "This product has an invalid price.",
                "price": "-50.00"
            },
            format="json"
        )

        # The serializer should reject a negative product price.
        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        # Confirm that the invalid product was not created.
        self.assertFalse(
            Product.objects.filter(
                name="Invalid Price Product"
            ).exists()
        )
