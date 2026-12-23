from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path(
        "stores/<int:store_id>/",
        views.store_detail,
        name="store_detail"
    ),

    path(
        "products/<int:product_id>/",
        views.product_detail,
        name="product_detail"
    ),

    path(
        "cart/add/<int:product_id>/",
        views.add_to_cart,
        name="add_to_cart"
    ),

    path(
        "cart/", views.cart_detail,
        name="cart_detail"
    ),

    path(
        "cart/update/<int:product_id>/",
        views.update_cart,
        name="update_cart"
    ),

    path(
        "cart/remove/<int:product_id>/",
        views.remove_from_cart,
        name="remove_from_cart"
    ),

    path(
        "checkout/",
        views.checkout,
        name="checkout"
    ),

    path(
        "order-success/<int:order_id>/",
        views.order_success,
        name="order_success"
    ),

    path(
        "orders/",
        views.order_history,
        name="order_history"
    ),

    path(
        "orders/<int:order_id>/",
        views.order_detail,
        name="order_detail"
    ),

    path(
        "vendor-dashboard/",
        views.vendor_dashboard,
        name="vendor_dashboard"
    ),

    path(
        "vendor/stores/create/",
        views.create_store,
        name="create_store"
    ),

    path(
        "vendor/stores/<int:store_id>/edit/",
        views.edit_store,
        name="edit_store"
    ),

    path(
        "vendor/stores/<int:store_id>/delete/",
        views.delete_store,
        name="delete_store"
    ),

    path(
        "vendor/stores/<int:store_id>/products/create/",
        views.create_product,
        name="create_product"
    ),

    path(
        "vendor/products/<int:product_id>/edit/",
        views.edit_product,
        name="edit_product"
    ),

    path(
        "vendor/products/<int:product_id>/delete/",
        views.delete_product,
        name="delete_product"
    ),

    path(
        "products/<int:product_id>/review/",
        views.add_review,
        name="add_review"
    ),

    path(
        "reviews/<int:review_id>/respond/",
        views.respond_to_review,
        name="respond_to_review"
    ),

    path(
        "switch-mode/",
        views.switch_mode,
        name="switch_mode"
    ),

    # Display posts from JSONPlaceholder API.
    path(
        "external-posts/",
        views.external_posts,
        name="external_posts"
    ),
]
