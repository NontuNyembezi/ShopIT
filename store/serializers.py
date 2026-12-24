"""Define serializers for store, product and review API data."""

from rest_framework import serializers
from .models import Store, Product, Review, ReviewResponse


class StoreSerializer(serializers.ModelSerializer):
    """Convert store model instances to and from API representations.

    Handles the store's owner, name, description and timestamp fields.
    The store ID, owner and timestamps are read-only in API requests.
    """

    class Meta:
        """Specify the model and fields used by the store serializer."""

        model = Store
        fields = [
            'id',
            'owner',
            'name',
            'description',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'owner',
            'created_at',
            'updated_at',
        ]


class ProductSerializer(serializers.ModelSerializer):
    """Convert product model instances to and from API representations.

    Handles product details, pricing, images and availability.
    The product ID, store, availability status and timestamps are read-only.
    """

    class Meta:
        """Specify the model and fields used by the product serializer."""

        model = Product
        fields = [
            'id',
            'store',
            'name',
            'description',
            'price',
            'image',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'store',
            'is_active',
            'created_at',
            'updated_at',
        ]


class ReviewResponseSerializer(serializers.ModelSerializer):
    """Convert vendor review responses into API representations.

    Provides the vendor response and related identification and timestamp
    fields. All fields are read-only when returned through the API.
    """

    class Meta:
        """Specify the model and fields used by the response serializer."""

        model = ReviewResponse
        fields = [
            'id',
            'vendor',
            'response',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields


class ReviewSerializer(serializers.ModelSerializer):
    """Convert product reviews into API representations.

    Includes the review's customer, product, rating and comment, along with
    its verification status and any associated vendor response.
    All review fields are read-only when returned through the API.
    """

    response = ReviewResponseSerializer(read_only=True)

    class Meta:
        """Specify the model and fields used by the review serializer."""

        model = Review
        fields = [
            'id',
            'customer',
            'product',
            'rating',
            'comment',
            'is_verified',
            'response',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields
