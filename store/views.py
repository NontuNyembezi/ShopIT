from django.shortcuts import render, get_object_or_404, redirect
from .models import (
    Store,
    Product,
    Order,
    OrderItem,
    Review,
    ReviewResponse
)
from .cart import Cart
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.core.mail import send_mail
from django.conf import settings
from .forms import StoreForm, ProductForm, ReviewForm, ReviewResponseForm
from django.views.decorators.http import require_POST
from .functions.jsonplaceholder import get_posts


def home(request):
    """
    Display the homepage with the available stores.

    Determine whether the current user is a vendor and which workspace
    they are using. If a user is no longer a vendor but their session
    still specifies vendor mode, reset their workspace to buyer mode.

    Args:
        request: The HTTP request received from the browser.

    Returns:
        HttpResponse: The rendered homepage.
    """
    stores = Store.objects.all().order_by("-created_at")

    is_vendor = False
    workspace_mode = "buyer"

    if request.user.is_authenticated:
        is_vendor = request.user.groups.filter(
            name="Vendors"
        ).exists()

        workspace_mode = request.session.get(
            "workspace_mode",
            "buyer"
        )

        if workspace_mode == "vendor" and not is_vendor:
            workspace_mode = "buyer"
            request.session["workspace_mode"] = "buyer"

    return render(
        request,
        "store/home.html",
        {
            "stores": stores,
            "is_vendor": is_vendor,
            "workspace_mode": workspace_mode
        }
    )


def store_detail(request, store_id):
    """
    Display a store and its active products.

    Retrieve the requested store and filter its products to include
    only those currently marked as active.

    Args:
        request: The HTTP request received from the browser.
        store_id: The ID of the store to retrieve.

    Returns:
        HttpResponse: The rendered store detail page.

    Raises:
        Http404: If the requested store does not exist.
    """
    store = get_object_or_404(Store, id=store_id)

    products = store.products.filter(is_active=True)

    return render(
        request,
        "store/store_detail.html",
        {
            "store": store,
            "products": products
        }
    )


def product_detail(request, product_id):
    """
    Display an active product and its customer reviews.

    Retrieve the requested active product and its reviews, ordered
    from newest to oldest.

    Args:
        request: The HTTP request received from the browser.
        product_id: The ID of the product to retrieve.

    Returns:
        HttpResponse: The rendered product detail page.

    Raises:
        Http404: If the product does not exist or is not active.
    """
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    reviews = product.reviews.all().order_by("-created_at")

    return render(
        request,
        "store/product_detail.html",
        {
            "product": product,
            "reviews": reviews
        }
    )


# Add a product to the shopping cart, provided the user does not own it.
def add_to_cart(request, product_id):
    """
    Add an active product to the user's shopping cart.

    Only process the addition when the request uses POST. Prevent
    authenticated users from adding products belonging to their own stores.

    Args:
        request: The HTTP request received from the browser.
        product_id: The ID of the product to add.

    Returns:
        HttpResponse: A redirect to the shopping cart.

    Raises:
        Http404: If the requested active product does not exist.
    """
    if request.method == "POST":
        product = get_object_or_404(
            Product,
            id=product_id,
            is_active=True
        )

        # Prevent authenticated users from adding their own products.
        if (
            request.user.is_authenticated
            and product.store.owner_id == request.user.id
        ):
            return redirect("cart_detail")

        cart = Cart(request)
        cart.add(product)

    return redirect("cart_detail")


def cart_detail(request):
    """
    Display the products and total value in the shopping cart.

    Retrieve active products from the session cart, remove unavailable
    products and products owned by the current user, and calculate
    each product's subtotal and the overall cart total.

    Args:
        request: The HTTP request received from the browser.

    Returns:
        HttpResponse: The rendered shopping cart page.
    """
    cart = Cart(request)

    cart_products = []
    total = 0

    # Retrieve active products currently stored in the session cart.
    available_products = Product.objects.filter(
        id__in=cart.cart.keys(),
        is_active=True
    )

    # Vendors must not have their own products available for
    # purchase in their shopping carts.
    if request.user.is_authenticated:
        available_products = available_products.exclude(
            store__owner=request.user
        )

    available_ids = {
        str(product.id)
        for product in available_products
    }

    # Remove unavailable or self-owned products from the session cart.
    for product_id in list(cart.cart.keys()):
        if product_id not in available_ids:
            del cart.cart[product_id]

    cart.save()

    # Calculate the subtotal for each product and the overall cart total.
    for product in available_products:
        quantity = cart.cart[str(product.id)]

        subtotal = product.price * quantity
        total += subtotal

        cart_products.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal
        })

    return render(
        request,
        "store/cart_detail.html",
        {
            "cart_products": cart_products,
            "total": total
        }
    )


def update_cart(request, product_id):
    """
    Update the quantity of a product in the shopping cart.

    Only process POST requests. Accept quantities from 1 to 99 and
    prevent authenticated users from updating their own products.

    Args:
        request: The HTTP request received from the browser.
        product_id: The ID of the product whose quantity is updated.

    Returns:
        HttpResponse: A redirect to the shopping cart.

    Raises:
        Http404: If the requested active product does not exist.
    """
    if request.method == "POST":
        product = get_object_or_404(
            Product,
            id=product_id,
            is_active=True
        )

        # Prevent users from changing the quantity of their own products.
        if (
            request.user.is_authenticated
            and product.store.owner_id == request.user.id
        ):
            return redirect("cart_detail")

        try:
            quantity = int(request.POST.get("quantity"))

            if 1 <= quantity <= 99:
                cart = Cart(request)
                cart.update(product, quantity)

        except (TypeError, ValueError):
            pass

    return redirect("cart_detail")


def remove_from_cart(request, product_id):
    """
    Remove a product from the shopping cart.

    Only process the removal when the request uses POST.

    Args:
        request: The HTTP request received from the browser.
        product_id: The ID of the product to remove.

    Returns:
        HttpResponse: A redirect to the shopping cart.

    Raises:
        Http404: If the requested product does not exist.
    """
    if request.method == "POST":
        product = get_object_or_404(
            Product,
            id=product_id
        )

        cart = Cart(request)
        cart.remove(product)

    return redirect("cart_detail")


@login_required
def checkout(request):
    """
    Process a customer's checkout and create an order.

    Validate the session cart, prevent customers from purchasing their
    own products, calculate the order total, and create the order and
    its order items within a database transaction. Send an itemised
    invoice to the customer's email address after a successful order.

    For GET requests, display the checkout page with the available
    products and their calculated total.

    Args:
        request: The authenticated customer's HTTP request.

    Returns:
        HttpResponse: The rendered checkout page or a redirect to
        another page depending on the checkout result.
    """
    cart = Cart(request)

    # Prevent checkout if the shopping cart is empty.
    if not cart.cart:
        return redirect("cart_detail")

    if request.method == "POST":
        order_items = []
        total = 0

        # Lock the selected products while checkout is being processed.
        # This helps prevent product data changing during the transaction.
        with transaction.atomic():
            products = Product.objects.select_for_update().filter(
                id__in=cart.cart.keys(),
                is_active=True
            )

            # Create a dictionary for quickly finding products by ID.
            product_lookup = {
                str(product.id): product
                for product in products
            }

            # Identify any products in the cart that belong to the customer.
            owned_product_ids = [
                product_id
                for product_id, product in product_lookup.items()
                if product.store.owner_id == request.user.id
            ]

            # Remove self-owned products and stop checkout if any are found.
            if owned_product_ids:
                for product_id in owned_product_ids:
                    del cart.cart[product_id]

                cart.save()
                return redirect("cart_detail")

            # Validate each cart item and calculate its subtotal.
            for product_id, quantity in cart.cart.items():
                product = product_lookup.get(product_id)

                if product is None:
                    continue

                # Ensure the requested quantity is valid.
                if quantity < 1 or quantity > 99:
                    return redirect("cart_detail")

                subtotal = product.price * quantity
                total += subtotal

                order_items.append({
                    "product": product,
                    "quantity": quantity,
                    "subtotal": subtotal
                })

            # Ensure every cart item was successfully retrieved.
            if len(order_items) != len(cart.cart):
                return redirect("cart_detail")

            # Create the order using the validated cart total.
            order = Order.objects.create(
                customer=request.user,
                total_amount=total
            )

            # Save each purchased product as an OrderItem.
            for item in order_items:
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    product_name=item["product"].name,
                    unit_price=item["product"].price,
                    quantity=item["quantity"]
                )

        # Empty the shopping cart after the order has been created.
        cart.cart.clear()
        cart.save()

        # Build an itemised invoice for the customer's order.
        invoice_lines = [
            "ShopIT INVOICE",
            f"Order number: {order.id}",
            f"Customer: {request.user.get_full_name() or request.user.email}",
            "",
            "ORDER DETAILS",
            "-" * 60,
            f"{'Product':<25} {'Qty':>5} {'Unit price':>12} {'Subtotal':>12}",
            "-" * 60,
        ]

        # Add each purchased product and its pricing information.
        for item in order.items.all():
            subtotal = item.subtotal

            invoice_lines.append(
                f"{item.product_name:<25} "
                f"{item.quantity:>5} "
                f"R{item.unit_price:>10.2f} "
                f"R{subtotal:>10.2f}"
            )

        # Add the order total and closing message.
        invoice_lines.extend([
            "-" * 60,
            f"TOTAL: R{order.total_amount:.2f}",
            "",
            "Thank you for shopping with ShopIT!",
            "Your order has been received."
        ])

        # Send the completed invoice to the customer's email address.
        send_mail(
            subject=f"ShopIT Invoice #{order.id}",
            message=(
                f"Hello {request.user.first_name or 'Customer'},\n\n"
                "Thank you for your order. Please find your invoice below.\n\n"
                + "\n".join(invoice_lines)
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[request.user.email],
            fail_silently=True
        )

        return redirect("order_success", order_id=order.id)

    # Prepare cart items and their total for the checkout page.
    checkout_items = []
    checkout_total = 0

    for product_id, quantity in cart.cart.items():
        product = Product.objects.filter(
            id=product_id,
            is_active=True
        ).first()

        if product is not None:
            subtotal = product.price * quantity
            checkout_total += subtotal

            checkout_items.append({
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal
            })

    # Redirect if any cart products are no longer available.
    if len(checkout_items) != len(cart.cart):
        return redirect("cart_detail")

    return render(
        request,
        "store/checkout.html",
        {
            "checkout_items": checkout_items,
            "checkout_total": checkout_total
        }
    )


@login_required
def order_success(request, order_id):
    """
    Display the confirmation page for a customer's order.

    Retrieve the requested order only if it belongs to the logged-in
    customer.

    Args:
        request: The authenticated customer's HTTP request.
        order_id: The ID of the order to retrieve.

    Returns:
        HttpResponse: The rendered order confirmation page.

    Raises:
        Http404: If the order does not exist or belongs to another user.
    """
    order = get_object_or_404(
        Order,
        id=order_id,
        customer=request.user
    )

    return render(
        request,
        "store/order_success.html",
        {"order": order}
    )


@login_required
def order_history(request):
    """
    Display the logged-in customer's order history.

    Retrieve the customer's orders and arrange them from newest
    to oldest.

    Args:
        request: The authenticated customer's HTTP request.

    Returns:
        HttpResponse: The rendered order history page.
    """
    orders = Order.objects.filter(
        customer=request.user
    ).order_by("-created_at")

    return render(
        request,
        "store/order_history.html",
        {"orders": orders}
    )


@login_required
def order_detail(request, order_id):
    """
    Display the details of an individual customer order.

    Retrieve the requested order and its related order items,
    ensuring that the order belongs to the logged-in customer.

    Args:
        request: The authenticated customer's HTTP request.
        order_id: The ID of the order to retrieve.

    Returns:
        HttpResponse: The rendered order detail page.

    Raises:
        Http404: If the order does not exist or belongs to another user.
    """
    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        id=order_id,
        customer=request.user
    )

    return render(
        request,
        "store/order_detail.html",
        {"order": order}
    )


@login_required
def vendor_dashboard(request):
    """
    Display the logged-in vendor's dashboard and stores.

    Verify that the user belongs to the Vendors group before
    retrieving their stores.

    Args:
        request: The authenticated user's HTTP request.

    Returns:
        HttpResponse: The rendered vendor dashboard or a redirect
        to the homepage if the user is not a vendor.
    """
    if not request.user.groups.filter(
        name="Vendors"
    ).exists():
        return redirect("home")

    stores = Store.objects.filter(
        owner=request.user
    ).order_by("-created_at")

    return render(
        request,
        "store/vendor_dashboard.html",
        {"stores": stores}
    )


@login_required
def create_store(request):
    """
    Allow an authenticated vendor to create a store.

    Validate the submitted store form, assign the logged-in vendor
    as the store owner, and save the new store.

    Args:
        request: The authenticated user's HTTP request.

    Returns:
        HttpResponse: The rendered store form or a redirect to the
        vendor dashboard after successful creation.
    """
    if not request.user.groups.filter(name="Vendors").exists():
        return redirect("home")

    if request.method == "POST":
        form = StoreForm(request.POST)

        if form.is_valid():
            # Create the store object but do not immediately
            # save it to the database. Assign its owner first,
            # then save.
            store = form.save(commit=False)
            store.owner = request.user
            store.save()

            return redirect("vendor_dashboard")

    else:
        form = StoreForm()

    return render(
        request,
        "store/store_form.html",
        {
            "form": form,
            "page_title": "Create Store"
        }
    )


@login_required
def edit_store(request, store_id):
    """
    Allow a vendor to edit one of their own stores.

    Retrieve the store using both its ID and the logged-in user
    as its owner. Validate and save the submitted changes.

    Args:
        request: The authenticated user's HTTP request.
        store_id: The ID of the store to edit.

    Returns:
        HttpResponse: The rendered store form or a redirect to the
        vendor dashboard after a successful update.

    Raises:
        Http404: If the store does not exist or belongs to another user.
    """
    if not request.user.groups.filter(name="Vendors").exists():
        return redirect("home")

    store = get_object_or_404(
        Store,
        id=store_id,
        owner=request.user
    )

    if request.method == "POST":
        form = StoreForm(request.POST, instance=store)

        if form.is_valid():
            form.save()
            return redirect("vendor_dashboard")

    else:
        form = StoreForm(instance=store)

    return render(
        request,
        "store/store_form.html",
        {
            "form": form,
            "page_title": "Edit Store"
        }
    )


@login_required
def delete_store(request, store_id):
    """
    Allow a vendor to delete one of their own stores.

    Retrieve the store using its ID and the logged-in user as its
    owner. Delete it when the request uses POST; otherwise,
    display the deletion confirmation page.

    Args:
        request: The authenticated user's HTTP request.
        store_id: The ID of the store to delete.

    Returns:
        HttpResponse: The rendered confirmation page or a redirect
        to the vendor dashboard after deletion.

    Raises:
        Http404: If the store does not exist or belongs to another user.
    """
    if not request.user.groups.filter(name="Vendors").exists():
        return redirect("home")

    store = get_object_or_404(
        Store,
        id=store_id,
        owner=request.user
    )

    if request.method == "POST":
        store.delete()
        return redirect("vendor_dashboard")

    return render(
        request,
        "store/store_confirm_delete.html",
        {"store": store}
    )


@login_required
def create_product(request, store_id):
    """
    Allow a vendor to add a product to one of their own stores.

    Retrieve the store using its ID and the logged-in user as its
    owner. Validate the submitted product form, assign the store
    to the new product, and save it.

    Args:
        request: The authenticated user's HTTP request.
        store_id: The ID of the store receiving the new product.

    Returns:
        HttpResponse: The rendered product form or a redirect to
        the vendor dashboard after successful creation.

    Raises:
        Http404: If the store does not exist or belongs to another user.
    """
    if not request.user.groups.filter(name="Vendors").exists():
        return redirect("home")

    store = get_object_or_404(
        Store,
        id=store_id,
        owner=request.user
    )

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)

        if form.is_valid():
            product = form.save(commit=False)
            product.store = store
            product.save()

            return redirect("vendor_dashboard")

    else:
        form = ProductForm()

    return render(
        request,
        "store/product_form.html",
        {
            "form": form,
            "page_title": "Add Product",
            "store": store
        }
    )


@login_required
def edit_product(request, product_id):
    """
    Allow a vendor to edit one of their own products.

    Retrieve the product through its store ownership relationship.
    Validate and save the submitted changes, including any uploaded
    product image.

    Args:
        request: The authenticated user's HTTP request.
        product_id: The ID of the product to edit.

    Returns:
        HttpResponse: The rendered product form or a redirect to
        the vendor dashboard after a successful update.

    Raises:
        Http404: If the product does not exist or belongs to another user.
    """
    if not request.user.groups.filter(name="Vendors").exists():
        return redirect("home")

    product = get_object_or_404(
        Product,
        id=product_id,
        store__owner=request.user
    )

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product
        )

        if form.is_valid():
            form.save()
            return redirect("vendor_dashboard")

    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "store/product_form.html",
        {
            "form": form,
            "page_title": "Edit Product",
            "store": product.store
        }
    )


@login_required
def delete_product(request, product_id):
    """
    Allow a vendor to delete one of their own products.

    Retrieve the product through its store ownership relationship.
    Delete it when the request uses POST; otherwise, display the
    deletion confirmation page.

    Args:
        request: The authenticated user's HTTP request.
        product_id: The ID of the product to delete.

    Returns:
        HttpResponse: The rendered confirmation page or a redirect
        to the vendor dashboard after deletion.

    Raises:
        Http404: If the product does not exist or belongs to another user.
    """
    if not request.user.groups.filter(name="Vendors").exists():
        return redirect("home")

    product = get_object_or_404(
        Product,
        id=product_id,
        store__owner=request.user
    )

    if request.method == "POST":
        product.delete()
        return redirect("vendor_dashboard")

    return render(
        request,
        "store/product_confirm_delete.html",
        {"product": product}
    )


@login_required
def add_review(request, product_id):
    """
    Allow an authenticated customer to submit a product review.

    Retrieve the active product, validate the submitted review form,
    and associate the review with the logged-in customer and product.
    Mark the review as verified if the customer has a completed order
    containing that product.

    Args:
        request: The authenticated customer's HTTP request.
        product_id: The ID of the product being reviewed.

    Returns:
        HttpResponse: The rendered review form or a redirect to the
        product detail page after successful submission.

    Raises:
        Http404: If the requested product does not exist or is inactive.
    """
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    if request.method == "POST":
        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.customer = request.user
            review.product = product

            review.is_verified = OrderItem.objects.filter(
                order__customer=request.user,
                order__status=Order.Status.COMPLETED,
                product=product
            ).exists()

            review.save()

            return redirect(
                "product_detail",
                product_id=product.id
            )

    else:
        form = ReviewForm()

    return render(
        request,
        "store/review_form.html",
        {
            "form": form,
            "product": product
        }
    )


@login_required
def respond_to_review(request, review_id):
    """
    Allow a vendor to respond to a review of one of their products.

    Verify that the logged-in user belongs to the Vendors group and
    that the review belongs to a product in one of their stores.
    Create a new response or update an existing response.

    Args:
        request: The authenticated user's HTTP request.
        review_id: The ID of the review being answered.

    Returns:
        HttpResponse: The rendered response form or a redirect to
        the related product detail page after successful submission.

    Raises:
        Http404: If the review does not exist or does not belong to
        one of the logged-in vendor's stores.
    """
    if not request.user.groups.filter(
        name="Vendors"
    ).exists():
        return redirect("home")

    review = get_object_or_404(
        Review,
        id=review_id,
        product__store__owner=request.user
    )

    response_instance = ReviewResponse.objects.filter(
        review=review
    ).first()

    if request.method == "POST":
        form = ReviewResponseForm(
            request.POST,
            instance=response_instance
        )

        if form.is_valid():
            response = form.save(commit=False)
            response.review = review
            response.vendor = request.user
            response.save()

            return redirect(
                "product_detail",
                product_id=review.product.id
            )

    else:
        form = ReviewResponseForm(
            instance=response_instance
        )

    return render(
        request,
        "store/review_response_form.html",
        {
            "form": form,
            "review": review
        }
    )


# Create a vendor and buyer mode for users who are registered
# as both, to toggle between.
@login_required
@require_POST
def switch_mode(request):
    """
    Switch an authenticated user's workspace between buyer and vendor mode.

    Only users who belong to the Vendors group can switch to vendor mode.
    Store the selected workspace mode in the user's session.

    Args:
        request: The authenticated user's HTTP POST request.

    Returns:
        HttpResponse: A redirect to the vendor dashboard or homepage.
    """
    mode = request.POST.get("mode")

    if mode not in ["buyer", "vendor"]:
        return redirect("home")

    is_vendor = request.user.groups.filter(
        name="Vendors"
    ).exists()

    if mode == "vendor" and not is_vendor:
        return redirect("home")

    request.session["workspace_mode"] = mode

    if mode == "vendor":
        return redirect("vendor_dashboard")

    return redirect("home")


def external_posts(request):
    """
    Retrieve posts from JSONPlaceholder and display them in a template.

    Read an optional user ID from the URL query string and pass it
    to the helper function that retrieves the external API data.

    Args:
        request: The HTTP request received from the browser.

    Returns:
        HttpResponse: The rendered external posts page.
    """
    # Retrieve the user ID from the URL query string, if supplied.
    user_id = request.GET.get("user_id")

    # Convert the user ID from a string to an integer when valid.
    if user_id:
        try:
            user_id = int(user_id)
        except ValueError:
            user_id = None

    posts = get_posts(user_id=user_id)

    # Package the data so that the HTML template can access it.
    context = {
        "posts": posts,
        "selected_user_id": user_id
    }

    return render(
        request,
        "store/external_posts.html",
        context
    )
