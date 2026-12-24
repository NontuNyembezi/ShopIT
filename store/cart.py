"""Manage shopping cart data stored in a user's session."""


class Cart:
    """Provide methods for managing a user's session-based shopping cart.

    The cart stores product IDs and quantities in the user's session rather
    than creating a separate database record for each shopping cart.
    """

    def __init__(self, request):
        """Initialise the cart using the current user's session.

        Retrieves the existing cart from the session or creates an empty
        cart if one does not already exist.

        Args:
            request (HttpRequest): The current HTTP request containing the
                user's session.
        """

        self.session = request.session

        cart = self.session.get("cart")

        if cart is None:
            cart = {}
            self.session["cart"] = cart

        self.cart = cart

    def add(self, product, quantity=1):
        """Add a product to the cart or increase its existing quantity.

        The quantity is capped at 99 units per product.

        Args:
            product (Product): The product being added to the cart.
            quantity (int): The number of units to add. Defaults to 1.
        """

        product_id = str(product.id)

        if product_id not in self.cart:
            self.cart[product_id] = 0

        self.cart[product_id] = min(
            self.cart[product_id] + quantity,
            99
        )

        self.save()

    def update(self, product, quantity):
        """Replace the quantity of an existing cart item.

        Args:
            product (Product): The product whose quantity must be updated.
            quantity (int): The new quantity for the product.
        """

        product_id = str(product.id)

        self.cart[product_id] = quantity

        self.save()

    def remove(self, product):
        """Remove a product from the cart if it exists.

        Args:
            product (Product): The product to remove from the cart.
        """

        product_id = str(product.id)

        if product_id in self.cart:
            del self.cart[product_id]

        self.save()

    def save(self):
        """Save the current cart data to the user's session.

        Marks the session as modified so Django knows that the session
        contents must be saved.
        """

        self.session["cart"] = self.cart
        self.session.modified = True
