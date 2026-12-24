"""Define the database models for stores, products, orders and reviews."""

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


class Store(models.Model):
    """Represent a store owned by a ShopIT vendor.

    Each store belongs to a user account and contains information about
    the store's name, description and creation or update dates.
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        # deleting a store must also delete its products
        on_delete=models.CASCADE,
        related_name="stores"
    )
    name = models.CharField(max_length=150)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return the store's name as its readable string representation.

        Returns:
            str: The name of the store.
        """

        return self.name


class Product(models.Model):
    """Represent a product listed within a vendor's store.

    Each product belongs to a store and contains its name, description,
    price, optional image and availability status.
    """

    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name="products"
    )
    name = models.CharField(max_length=150)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return the product's name as its readable string representation.

        Returns:
            str: The name of the product.
        """

        return self.name


class Order(models.Model):
    """Represent an order placed by a ShopIT customer.

    Stores the customer who placed the order, its current status, total
    amount and the dates on which it was created and updated.
    """

    class Status(models.TextChoices):
        """Define the available statuses for an order."""

        PENDING = "PENDING", "Pending"
        CONFIRMED = "CONFIRMED", "Confirmed"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders"
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return the order ID and customer's email as a readable string.

        Returns:
            str: A string identifying the order and its customer.
        """

        return f"Order {self.id} - {self.customer.email}"


class OrderItem(models.Model):
    """Represent an individual product included in a customer's order.

    Stores the product reference, product name and unit price at the time
    of purchase, together with the quantity ordered.
    """

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items"
    )
    product_name = models.CharField(max_length=150)
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    quantity = models.PositiveIntegerField()

    def __str__(self):
        """Return the product name and ordered quantity as a readable string.

        Returns:
            str: The product name followed by its quantity.
        """

        return f"{self.product_name} x {self.quantity}"

    # Access subtotal like an ordinary object instead of
    # calling it as a method.
    @property
    def subtotal(self):
        """Calculate the subtotal for this order item.

        Multiplies the unit price by the quantity ordered.

        Returns:
            Decimal: The total price for this order item.
        """

        return self.unit_price * self.quantity


class Review(models.Model):
    """Represent a customer's review of a product.

    Stores the customer's rating and comment, whether the review is
    verified, and the dates on which it was created and updated.
    """

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="reviews"
    )
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return the product name and review rating as a readable string.

        Returns:
            str: The product name followed by the rating out of five.
        """

        return f"{self.product.name} - {self.rating}/5"


class ReviewResponse(models.Model):
    """Represent a vendor's response to a customer's product review.

    Each review can have one response, linked to the vendor who submitted it.
    """

    review = models.OneToOneField(
        Review,
        on_delete=models.CASCADE,
        related_name="response"
    )
    vendor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="review_responses"
    )
    response = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return a readable description identifying the related review.

        Returns:
            str: A string containing the ID of the associated review.
        """

        return f"Response to review {self.review.id}"
