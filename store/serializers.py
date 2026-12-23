from rest_framework import serializers
from .models import Store, Product, Review, ReviewResponse


class StoreSerializer(serializers.ModelSerializer):

    class Meta:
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

    class Meta:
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

    class Meta:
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

    response = ReviewResponseSerializer(read_only=True)

    class Meta:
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
