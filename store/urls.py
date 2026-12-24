"""Define URL routes for the ShopIT store and shopping functionality."""

from django.urls import path
from . import views

urlpatterns = [
    # Display the ShopIT homepage and available products.
    path("", views.home, name="home"),

    # Display the details of a selected store.
    path(
        "stores/<int:store_id>/",
        views.store_detail,
        name="store_detail"
    ),

    # Display the details of a selected product.
    path(
        "products/<int:product_id>/",
        views.product_detail,
        name="product_detail"
    ),

    # Add a selected product to the customer's shopping cart.
    path(
        "cart/add/<int:product_id>/",
        views.add_to_cart,
        name="add_to_cart"
    ),

    # Display the current contents of the shopping cart.
    path(
        "cart/",
        views.cart_detail,
        name="cart_detail"
    ),

    # Update the quantity of a product in the shopping cart.
    path(
        "cart/update/<int:product_id>/",
        views.update_cart,
        name="update_cart"
    ),

    # Remove a product from the shopping cart.
    path(
        "cart/remove/<int:product_id>/",
        views.remove_from_cart,
        name="remove_from_cart"
    ),

    # Process the customer's checkout and create an order.
    path(
        "checkout/",
        views.checkout,
        name="checkout"
    ),

    # Display the confirmation page for a successfully placed order.
    path(
        "order-success/<int:order_id>/",
        views.order_success,
        name="order_success"
    ),

    # Display the authenticated customer's order history.
    path(
        "orders/",
        views.order_history,
        name="order_history"
    ),

    # Display the details of a selected order.
    path(
        "orders/<int:order_id>/",
        views.order_detail,
        name="order_detail"
    ),

    # Display the vendor dashboard and the vendor's own stores and products.
    path(
        "vendor-dashboard/",
        views.vendor_dashboard,
        name="vendor_dashboard"
    ),

    # Allow a vendor to create a new store.
    path(
        "vendor/stores/create/",
        views.create_store,
        name="create_store"
    ),

    # Allow a vendor to edit one of their own stores.
    path(
        "vendor/stores/<int:store_id>/edit/",
        views.edit_store,
        name="edit_store"
    ),

    # Allow a vendor to delete one of their own stores.
    path(
        "vendor/stores/<int:store_id>/delete/",
        views.delete_store,
        name="delete_store"
    ),

    # Allow a vendor to add a product to one of their own stores.
    path(
        "vendor/stores/<int:store_id>/products/create/",
        views.create_product,
        name="create_product"
    ),

    # Allow a vendor to edit one of their own products.
    path(
        "vendor/products/<int:product_id>/edit/",
        views.edit_product,
        name="edit_product"
    ),

    # Allow a vendor to delete one of their own products.
    path(
        "vendor/products/<int:product_id>/delete/",
        views.delete_product,
        name="delete_product"
    ),

    # Allow a customer to submit a review for a product.
    path(
        "products/<int:product_id>/review/",
        views.add_review,
        name="add_review"
    ),

    # Allow a vendor to respond to a review of one of their products.
    path(
        "reviews/<int:review_id>/respond/",
        views.respond_to_review,
        name="respond_to_review"
    ),

    # Allow users to switch between their available buyer and vendor modes.
    path(
        "switch-mode/",
        views.switch_mode,
        name="switch_mode"
    ),

    # Retrieve and display sample posts from the external JSONPlaceholder API.
    path(
        "external-posts/",
        views.external_posts,
        name="external_posts"
    ),
]
