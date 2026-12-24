"""Configure the store, product, order and review admin interfaces."""

from django.contrib import admin
from .models import (
    Store,
    Product,
    Order,
    OrderItem,
    Review,
    ReviewResponse
)


class ProductInline(admin.TabularInline):
    """Display products within their associated store in the admin
    interface."""

    model = Product
    extra = 0


class OrderItemInline(admin.TabularInline):
    """Display order items within their associated order in the admin
    interface."""

    model = OrderItem
    extra = 0


class ReviewResponseInline(admin.StackedInline):
    """Display a vendor's response within the associated review."""

    model = ReviewResponse
    extra = 0
    max_num = 1


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    """Configure how administrators view and manage stores.

    Displays store names, owners and creation dates, and allows administrators
    to search stores by name or the owner's email address.
    """

    list_display = ("name", "owner", "created_at")
    search_fields = ("name", "owner__email")

    # Display the store's products when an administrator opens a store.
    inlines = [ProductInline]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Configure how administrators view and manage products.

    Provides product information, availability filters and search fields.
    """

    list_display = ("name", "store", "price", "is_active")
    list_filter = ("is_active", "store")
    search_fields = ("name", "store__name")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Configure how administrators view and manage customer orders.

    Displays order details, provides status and date filters, and includes
    the individual order items within each order.
    """

    list_display = (
        "id",
        "customer",
        "status",
        "total_amount",
        "created_at"
    )
    list_filter = ("status", "created_at")
    search_fields = ("customer__email",)
    inlines = [OrderItemInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Configure how administrators view and manage customer reviews.

    Displays review details, provides rating and verification filters,
    and includes the vendor's response within the associated review.
    """

    list_display = (
        "product",
        "customer",
        "rating",
        "is_verified",
        "created_at"
    )
    list_filter = ("rating", "is_verified", "created_at")
    search_fields = ("product__name", "customer__email")
    inlines = [ReviewResponseInline]
