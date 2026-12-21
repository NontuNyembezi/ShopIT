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
    model = Product
    extra = 0


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


class ReviewResponseInline(admin.StackedInline):
    model = ReviewResponse
    extra = 0
    max_num = 1


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "created_at")
    search_fields = ("name", "owner__email")
    # If admin opens a store, its products will also display.
    # If admin opens a review, the vendor response will also display.
    inlines = [ProductInline]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "store", "price", "is_active")
    list_filter = ("is_active", "store")
    search_fields = ("name", "store__name")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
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
