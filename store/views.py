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


def home(request):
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


# Use POST instead of GET because adding a product to cart
# changes data, it is not only data retrieval.
def add_to_cart(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(
            Product,
            id=product_id,
            is_active=True
        )

        cart = Cart(request)
        cart.add(product)

    return redirect("cart_detail")


def cart_detail(request):
    cart = Cart(request)

    cart_products = []
    total = 0

    available_products = Product.objects.filter(
        id__in=cart.cart.keys(),
        is_active=True
    )

    available_ids = {
        str(product.id)
        for product in available_products
    }

    for product_id in list(cart.cart.keys()):
        if product_id not in available_ids:
            del cart.cart[product_id]

    cart.save()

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
    if request.method == "POST":
        product = get_object_or_404(
            Product,
            id=product_id,
            is_active=True
        )

        try:
            quantity = int(request.POST.get("quantity"))

            if 1 <= quantity <= 99:
                cart = Cart(request)
                cart.update(product, quantity)

        except (TypeError, ValueError):
            pass

    return redirect("cart_detail")


def remove_from_cart(request, product_id):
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
    cart = Cart(request)

    if not cart.cart:
        return redirect("cart_detail")

    if request.method == "POST":
        order_items = []
        total = 0

        with transaction.atomic():
            products = Product.objects.select_for_update().filter(
                id__in=cart.cart.keys(),
                is_active=True
            )

            product_lookup = {
                str(product.id): product
                for product in products
            }

            for product_id, quantity in cart.cart.items():
                product = product_lookup.get(product_id)

                if product is None or not isinstance(quantity, int):
                    return redirect("cart_detail")

                if quantity < 1 or quantity > 99:
                    return redirect("cart_detail")

                subtotal = product.price * quantity
                total += subtotal

                order_items.append({
                    "product": product,
                    "quantity": quantity,
                    "subtotal": subtotal
                })

            if len(order_items) != len(cart.cart):
                return redirect("cart_detail")

            order = Order.objects.create(
                customer=request.user,
                total_amount=total
            )

            for item in order_items:
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    product_name=item["product"].name,
                    unit_price=item["product"].price,
                    quantity=item["quantity"]
                )

        cart.cart.clear()
        cart.save()

        send_mail(
            subject=f"ShopIT Order Confirmation #{order.id}",
            message=(
                f"Hello {request.user.first_name},\n\n"
                f"Thank you for your order on ShopIT.\n"
                f"Your order number is {order.id}.\n"
                f"Your order total is R{order.total_amount}.\n\n"
                "We have received your order."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[request.user.email],
            fail_silently=True
        )

        return redirect("order_success", order_id=order.id)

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
    if not request.user.groups.filter(name="Vendors").exists():
        return redirect("home")

    if request.method == "POST":
        form = StoreForm(request.POST)

        if form.is_valid():
            # create the store object but do not immediately
            # save it to the database. Assign its owner first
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
# as both, to toggle between
@login_required
@require_POST
def switch_mode(request):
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
