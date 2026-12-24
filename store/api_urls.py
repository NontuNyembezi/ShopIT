"""Define URL routes for the store application's REST API."""

from django.urls import path
from . import api_views

urlpatterns = [
    # Allow vendors to create a new store.
    path(
        "stores/",
        api_views.api_create_store,
        name="api_create_store"
    ),

    # Allow buyers and vendors to retrieve products.
    # Allow vendors to add products to their own stores.
    path(
        "stores/<int:store_id>/products/",
        api_views.api_store_products,
        name="api_store_products"
    ),

    # Allow users to retrieve the stores belonging to a specified vendor.
    path(
        "vendors/<int:vendor_id>/stores/",
        api_views.api_vendor_stores,
        name="api_vendor_stores"
    ),

    # Allow authenticated vendors to retrieve reviews for their own products.
    path(
        "vendor/reviews/",
        api_views.api_vendor_reviews,
        name="api_vendor_reviews"
    ),
]
